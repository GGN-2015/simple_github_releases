import requests
from live_chrono import LiveChrono
import time

from typing import Optional

def get_github_releases_raw(
        owner: str, 
        repo: str, 
        token: Optional[str] = None, 
        max_fail_cnt:int=5, 
        show_current_found:bool=True, 
        top_list:Optional[int]=None,
        per_page:int=100) -> list[str]:
    
    headers = {
        "Accept": "application/vnd.github.v3+json"
    }
    if token:
        headers["Authorization"] = f"token {token}"

    base_url = f"https://api.github.com/repos/{owner}/{repo}/releases"
    page = 1
    per_page = max(min(per_page, 100), 0)
    if top_list is not None:
        per_page = max(min(per_page, top_list), 1)
    all_urls = []

    while True:
        params = {"page": page, "per_page": per_page}

        fail_cnt = 0
        while True:
            try:
                resp = requests.get(base_url, headers=headers, params=params)
                resp.raise_for_status()  # Raise HTTP errors
                break
            except Exception as e:
                fail_cnt += 1
                if show_current_found:
                    print(f"\rCurrent releases found: {len(all_urls)}, Current fail_cnt: {fail_cnt}")
                if fail_cnt >= max_fail_cnt:
                    raise RuntimeError(f"Max fail count ({max_fail_cnt}) exceeded. error message: {str(e)}")
                time.sleep(5.0)

        releases = resp.json()
        if not releases:
            break

        # Extract Release webpage URLs
        for item in releases:
            all_urls.append(item["html_url"])
        
        if len(releases) > 0 and show_current_found:
            print(f"\rCurrent releases found: {len(all_urls)}")

        if top_list is not None and len(all_urls) >= top_list:
            break

        time.sleep(max(1.0, per_page/30.0))
        page += 1
    return all_urls

def get_github_releases(
        owner: str, 
        repo: str, 
        token: Optional[str] = None, 
        show_time:bool=True, 
        top_list:Optional[int]=None, 
        show_current_found:bool=True,
        per_page:int=100) -> list[str]:

    ans_lis = [[]]
    def work():
        ans_lis[0] = get_github_releases_raw(owner, repo, token, show_current_found=show_current_found, top_list=top_list, per_page=per_page)

    if show_time:
        with LiveChrono(display_format="[Time Elapsed] %H:%M:%S") as live_chrono:
            work()
    else:
        work()

    if top_list is not None:
        ans_lis[0] = ans_lis[0][:top_list]
    return ans_lis[0]

if __name__ == "__main__":
    REPO_OWNER = "gohugoio"   # Username / Organization Name
    REPO_NAME = "hugo"        # Repository name
    GITHUB_TOKEN = ""         # Fill for private repos / rate limits, leave empty for public

    try:
        print("Fetching Release links...")
        url_list = get_github_releases(REPO_OWNER, REPO_NAME, GITHUB_TOKEN, show_current_found=False, show_time=True, top_list=1)

        # Print results
        print(f"- Total Releases found: {len(url_list)}")
        print("- Latest ten releases")
        for url in url_list[:10]:
            print("  -", url)

    except Exception as e:
        print(f"Execution failed: {str(e)}")
