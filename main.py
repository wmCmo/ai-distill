import requests
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv('API_KEY')

headers = {"Authorization": f"Bearer {API_KEY}",
           "Notion-Version": "2022-06-28"}


def get_end_point(url):
    return f"https://api.notion.com/v1/blocks/{url}/children?page_size=100"


def get_children(id):
    return requests.get(url=get_end_point(id), headers=headers).json()


def handler(pd: "pipedream"):
    # Reference data from previous steps
    page_url = pd.steps["trigger"]["event"]["body"]["data"]["id"]

    page_content = get_children(page_url)
    # print(page_content)
    feed = []
    for block in page_content["results"]:
        block_type = block["type"]
        if block_type not in has_rich_text:
            continue
        rich_text = ""
        for rich_text_block in block[block_type]:
            rich_text += rich_text_block
            print("hello")
        feed.append(rich_text)
    print(feed)
    # Return data for use in future steps

    return {"foo": {"test": True}}


has_rich_text = ["heading_" + i for i in range(1, 4)] + ["to_do", "bulleted_list_item",
                                                         "numbered_list_item", "toggle", "code", "paragraph", "callout", "quote"]
