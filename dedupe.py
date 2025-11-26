from rapidfuzz import fuzz
from db import SessionLocal, Record
from canonicalize import canonicalize, fingerprint
import redis
import os
from joblib import load

REDIS_URL = os.environ.get('REDIS_URL','redis://localhost:6379/0')
redis_client = redis.from_url(REDIS_URL)
MODEL_PATH = os.environ.get('MODEL_PATH','model.pkl')

try:
    clf = load(MODEL_PATH)
except Exception:
    clf = None

BLOOM_SET = 'fp_set'

def is_probably_present(fp: str) -> bool:
    return redis_client.sismember(BLOOM_SET, fp)

def mark_present(fp: str):
    redis_client.sadd(BLOOM_SET, fp)

def combined_similarity(a: dict, b: dict) -> float:
    name_sim = fuzz.token_set_ratio(a.get('name',''), b.get('name',''))
    addr_sim = fuzz.token_set_ratio(a.get('address',''), b.get('address',''))
    email_sim = 100 if (a.get('email') and b.get('email') and a.get('email')==b.get('email')) else 0
    phone_sim = 100 if (a.get('phone') and b.get('phone') and a.get('phone')==b.get('phone')) else 0
    score = (0.45*name_sim) + (0.35*addr_sim) + (0.1*email_sim) + (0.1*phone_sim)
    return score

def decide_and_write(raw_record: dict) -> dict:
    s = SessionLocal()
    try:
        can = canonicalize(raw_record)
        fp = fingerprint(can)

        if is_probably_present(fp):
            existing = s.query(Record).filter(Record.fingerprint == fp).first()
            if existing:
                return {'status':'duplicate','id':str(existing.id)}

        existing = s.query(Record).filter(Record.fingerprint == fp).first()
        if existing:
            mark_present(fp)
            return {'status':'duplicate','id':str(existing.id)}

        candidates = s.query(Record).order_by(Record.created_at.desc()).limit(200).all()
        best = None
        best_score = 0.0
        for c in candidates:
            cand_payload = c.payload
            cand_can = canonicalize(cand_payload)
            score = combined_similarity(can, cand_can)
            if score > best_score:
                best_score = score
                best = c

        if best_score >= 95:
            return {'status':'duplicate','id':str(best.id),'score':best_score}

        if 80 <= best_score < 95 and clf is not None and best is not None:
            prob = clf.predict_proba([[best_score]])[0,1]
            if prob > 0.9:
                return {'status':'duplicate','id':str(best.id),'score':best_score,'prob':float(prob)}

        new = Record(fingerprint=fp, source=raw_record.get('source'), payload=raw_record, status='unique')
        s.add(new)
        try:
            s.commit()
        except Exception as e:
            s.rollback()
            existing = s.query(Record).filter(Record.fingerprint == fp).first()
            if existing:
                mark_present(fp)
                return {'status':'duplicate','id':str(existing.id),'error':'race'}
            raise

        mark_present(fp)
        return {'status':'inserted','id':str(new.id)}
    finally:
        s.close()
