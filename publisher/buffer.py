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

_ch = None
def channel_id(service, required=True):
    """separation rule: only the sebhalyeg channel of that service may ever be used."""
    global _ch
    if service == "tiktok" and os.environ.get("BUFFER_TIKTOK_CHANNEL_ID"): return os.environ["BUFFER_TIKTOK_CHANNEL_ID"]
    if _ch is None: _ch = channels()
    cs = [c for c in _ch if c["service"].lower() == service and not c.get("isDisconnected")
          and "sebhalyeg" in (c.get("name", "") + c.get("displayName", "")).lower()]
    if len(cs) == 1: return cs[0]["id"]
    if not required and not cs: return None
    raise SystemExit(f"expected exactly one {service} channel 'sebhalyeg' in Buffer, found {len(cs)}")

def tiktok_channel_id(): return channel_id("tiktok")
def instagram_channel_id(): return channel_id("instagram", required=False)  # None = Instagram not in Buffer yet

def instagram_post(url, caption, due_utc_iso=None):
    # Buffer schedules it natively, so a late GitHub run can't make the post late.
    # metadata per https://developers.buffer.com/reference.html (InstagramPostMetadataInput: type, shouldShareToFeed)
    return _post(instagram_channel_id(), url, caption, due_utc_iso,
                 {"instagram": {"type": "reel", "shouldShareToFeed": True}})

def tiktok_post(url, caption, due_utc_iso=None):
    return _post(tiktok_channel_id(), url, caption, due_utc_iso)

def _post(channel, url, caption, due_utc_iso=None, metadata=None):
    m = """mutation($i:CreatePostInput!){createPost(input:$i){
      ... on PostActionSuccess { post { id status dueAt } }
      ... on MutationError { message } }}"""
    i = {"text": caption, "channelId": channel, "schedulingType": "automatic",
         "assets": [{"video": {"url": url}}]}
    if metadata: i["metadata"] = metadata
    if not due_utc_iso:  # documented modes are addToQueue/customScheduled; "now" = 2 minutes ahead
        due_utc_iso = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    i.update(mode="customScheduled", dueAt=due_utc_iso)
    res = gql(m, {"i": i})["createPost"]
    if "message" in res and "post" not in res: raise RuntimeError(f"Buffer: {res['message']}")
    return res["post"]

def delete_post(post_id):
    """Delete a scheduled (not yet sent) Buffer post. On a schema mismatch, print the mutation names so the fix is one step."""
    m = """mutation($i:DeletePostInput!){deletePost(input:$i){
      __typename ... on MutationError { message } }}"""
    try:
        return gql(m, {"i": {"id": post_id}})["deletePost"]
    except Exception as e:
        names = gql("query { __schema { mutationType { fields { name } } } }")["__schema"]["mutationType"]["fields"]
        raise RuntimeError(f"{e} | mutations: {[f['name'] for f in names]}")
