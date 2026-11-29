import os, requests, datetime as dt
# https://developers.buffer.com  (GraphQL, Bearer key from https://publish.buffer.com/settings/api)
API = "https://api.buffer.com"

def gql(query, variables=None):
    r = requests.post(API, json={"query": query, "variables": variables or {}}, timeout=60,
                      headers={"Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}"})
    if r.status_code == 429: raise RuntimeError(f"Buffer rate limit, retry after {r.headers.get('Retry-After')}s")
    r.raise_for_status(); j = r.json()
    if j.get("errors"): raise RuntimeError(f"Buffer: {j['errors']}")
    return j["data"]

def channels():
    org = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    out = []
    for o in org:
        q = 'query($o:OrganizationId!){channels(input:{organizationId:$o}){id name displayName service isDisconnected}}'
        out += gql(q, {"o": o["id"]})["channels"]
    return out

def tiktok_channel_id():
    cid = os.environ.get("BUFFER_TIKTOK_CHANNEL_ID")
    if cid: return cid
    tk = [c for c in channels() if c["service"].lower() == "tiktok"]
    # separation rule: only sebhalyeg may ever be used
    tk = [c for c in tk if "sebhalyeg" in (c.get("name", "") + c.get("displayName", "")).lower()]
    if len(tk) != 1: raise SystemExit(f"expected exactly one TikTok channel 'sebhalyeg' in Buffer, found {len(tk)}")
    return tk[0]["id"]

def tiktok_post(url, caption, due_utc_iso=None):
    m = """mutation($i:CreatePostInput!){createPost(input:$i){
      ... on PostActionSuccess { post { id status dueAt } }
      ... on MutationError { message } }}"""
    i = {"text": caption, "channelId": tiktok_channel_id(), "schedulingType": "automatic",
         "assets": [{"video": {"url": url}}]}
    if not due_utc_iso:  # documented modes are addToQueue/customScheduled; "now" = 2 minutes ahead
        due_utc_iso = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    i.update(mode="customScheduled", dueAt=due_utc_iso)
    res = gql(m, {"i": i})["createPost"]
    if "message" in res and "post" not in res: raise RuntimeError(f"Buffer: {res['message']}")
    return res["post"]
