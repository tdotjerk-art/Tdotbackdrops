"""First-party, opt-in, session-only storefront metrics."""
import re,time
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
EVENTS={'page_view','heartbeat','gallery','sizes','colour','add_quote','quote_cart','estimate','order_request','category','mode','fulfilment','account','policies','contact','remove','packages'}
PAGES={'/','/policies','/account'}
SOURCES={'direct','google','facebook','instagram','bing','other'}
DEVICES={'mobile','desktop'}
def init(c,execute):
    execute(c,'CREATE TABLE IF NOT EXISTS visitor_events (event_id TEXT PRIMARY KEY, session_id TEXT NOT NULL, created_at BIGINT NOT NULL, event TEXT NOT NULL, target TEXT NOT NULL, seconds INTEGER NOT NULL, source TEXT NOT NULL, device TEXT NOT NULL)')
    execute(c,'CREATE INDEX IF NOT EXISTS visitor_events_time ON visitor_events(created_at)')
    execute(c,'CREATE INDEX IF NOT EXISTS visitor_events_session ON visitor_events(session_id,created_at)')
def record(c,execute,d,products,now=None):
    if not isinstance(d,dict) or set(d)!={'id','session','event','target','seconds','source','device'}:raise ValueError('Invalid event')
    if any(not isinstance(d[k],str) or not re.fullmatch(r'[a-f0-9-]{36}',d[k]) for k in ('id','session')):raise ValueError('Invalid session')
    event,target,seconds=d['event'],d['target'],d['seconds']
    if not isinstance(event,str) or event not in EVENTS or not isinstance(target,str) or not isinstance(d['source'],str) or d['source'] not in SOURCES or not isinstance(d['device'],str) or d['device'] not in DEVICES:raise ValueError('Invalid event')
    if type(seconds) is not int or not 0<=seconds<=30 or (event!='heartbeat' and seconds!=0):raise ValueError('Invalid duration')
    if event in ('page_view','heartbeat'):
        if target not in PAGES:raise ValueError('Invalid page')
    elif event in ('add_quote','sizes','colour'):
        if target not in products and target!='general':raise ValueError('Invalid product')
    elif target!='general':raise ValueError('Invalid target')
    now=int(time.time()) if now is None else now
    # Cap per session, deduplicate retries; never collect IP, URL query, input values or account identity.
    count=execute(c,'SELECT COUNT(*) FROM visitor_events WHERE session_id=? AND created_at>?',(d['session'],now-86400)).fetchone()[0]
    if count>=1000:return
    execute(c,'INSERT INTO visitor_events VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(event_id) DO NOTHING',(d['id'],d['session'],now,event,target,seconds,d['source'],d['device']))
def report(c,execute,days,now=None):
    if days not in (1,7,30,90):raise ValueError('Invalid period')
    now=int(time.time()) if now is None else now
    tz=ZoneInfo('America/Toronto')
    today=datetime.fromtimestamp(now,tz).date()
    start=today-timedelta(days=days-1)
    cutoff=int(datetime.combine(start,datetime.min.time(),tz).timestamp())
    execute(c,'DELETE FROM visitor_events WHERE created_at<?',(now-90*86400,))
    sessions=execute(c,"SELECT session_id, SUM(seconds), SUM(CASE WHEN event='page_view' THEN 1 ELSE 0 END), MIN(created_at) FROM visitor_events WHERE created_at>=? GROUP BY session_id",(cutoff,)).fetchall()
    visits=[r for r in sessions if r[2]>0]
    daily={str(start+timedelta(days=i)):0 for i in range(days)}
    for r in visits:
        day=str(datetime.fromtimestamp(r[3],tz).date())
        if day in daily:daily[day]+=1
    clicks=execute(c,"SELECT event,target,COUNT(*) FROM visitor_events WHERE created_at>=? AND event NOT IN ('page_view','heartbeat') GROUP BY event,target ORDER BY COUNT(*) DESC LIMIT 30",(cutoff,)).fetchall()
    pages=execute(c,"SELECT target,COUNT(*) FROM visitor_events WHERE created_at>=? AND event='page_view' GROUP BY target ORDER BY COUNT(*) DESC",(cutoff,)).fetchall()
    source=execute(c,"SELECT source,COUNT(DISTINCT session_id) FROM visitor_events WHERE created_at>=? AND event='page_view' GROUP BY source ORDER BY COUNT(DISTINCT session_id) DESC",(cutoff,)).fetchall()
    device=execute(c,"SELECT device,COUNT(DISTINCT session_id) FROM visitor_events WHERE created_at>=? AND event='page_view' GROUP BY device",(cutoff,)).fetchall()
    funnel=execute(c,"SELECT event,COUNT(DISTINCT session_id) FROM visitor_events WHERE created_at>=? AND event IN ('add_quote','estimate','order_request') GROUP BY event",(cutoff,)).fetchall()
    return {'visits':len(visits),'page_views':sum(r[2] for r in visits),'average_seconds':round(sum(r[1] for r in visits)/len(visits)) if visits else 0,'daily':list(daily.items()),'clicks':clicks,'pages':pages,'sources':source,'devices':device,'funnel':funnel,'days':days}
