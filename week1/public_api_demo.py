from api_client import API_Error, request_json

BASE = "https://jsonplaceholder.typicode.com"

def demo_get():
    post = request_json('GET', f'{BASE}/posts/1')
    print("1. GET one post")
    print("   title:", post["title"])
    print("   keys :", list(post.keys()))

def demo_query_params():
    posts = request_json('GET', f'{BASE}/posts/', params={'userId': 1})
    print("2. GET with query parameters (?userId=1)")
    print("   posts returned:", len(posts))
    print("   first id      :", posts[0]["id"])
    
def demo_post():
    new_post = {'title': 'week01', 'body': 'Learning HTTP', 'userId': 1}
    created = request_json('POST', f'{BASE}/posts', json_body=new_post)
    print("3. POST with a JSON body")
    print("   server replied:", created)
    
def demo_not_found():
    print("4. A 404 is our mistake, so it must NOT be retried")
    try:
        request_json('GET', f'{BASE}/posts/999999')
    except API_Error as e:
        print("   caught ApiError, status =", e.status_code)
        print("   message:", e)

def demo_retry():
    print("5. A 429 IS retried, then we give up cleanly")
    try:
        request_json("GET", "https://httpbin.org/status/429", max_retries=1, backoff=0.5)
    except API_Error as error:
        print("   caught ApiError, status =", error.status_code)
        print("   message:", error)
        
def main() -> None:
    for demo in (demo_get, demo_query_params, demo_post, demo_not_found, demo_retry):
        demo()
        print()


if __name__ == "__main__":
    main()