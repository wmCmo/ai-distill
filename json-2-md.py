import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('API_KEY')


headers = {"Authorization": f"Bearer {API_KEY}",
           "Notion-Version": "2022-06-28"}


def get_end_point(url):
    return f"https://api.notion.com/v1/blocks/{url}/children?page_size=100"


def get_page(id):
    return requests.get(url=f"https://api.notion.com/v1/pages/{id}", headers=headers).json()


def get_children(id):
    return requests.get(url=get_end_point(id), headers=headers).json()


def to_md(id, layer):
    page_content = get_children(id)
    feed = []
    previous_list_num = 0
    for block in page_content["results"]:
        block_type = block["type"]
        if block_type == "divider":
            feed.append("---")
            continue
        if block_type in has_rich_text:
            rich_text = ""
            for rich_text_block in block[block_type]["rich_text"]:
                plain_text = rich_text_block["plain_text"]
                if rich_text_block["type"] == "equation":
                    rich_text += f"${plain_text}$"
                    continue
                annotations = rich_text_block["annotations"]
                if annotations["code"]:
                    plain_text = f"`{plain_text}`"
                if annotations["strikethrough"]:
                    plain_text = f"~~{plain_text}~~"
                if annotations["italic"]:
                    plain_text = f"_{plain_text}_"
                if annotations["bold"] or annotations["underline"]:
                    plain_text = f"*{plain_text}*"
                if annotations["color"] != "default":
                    plain_text = f"=={plain_text}=="
                rich_text += plain_text
            if block_type in type_2_md:
                rich_text = f"{type_2_md[block_type]} {rich_text}"
            elif block_type in special_2_md:
                if block_type == "numbered_list_item":
                    previous_list_num += 1
                    rich_text = f"{previous_list_num}. {rich_text}"
                else:
                    previous_list_num = 0
                    match block_type:
                        case "code":
                            rich_text = f"```\n{rich_text}\n```"
                        case "callout":
                            callout = [*callout_template]
                            icon = block["callout"]["icon"]
                            if icon["type"] == "emoji":
                                callout.insert(1, icon['emoji'])
                            callout.insert(-1, rich_text)
                            rich_text = "\n".join(callout)
        else:
            access = block[block_type]
            if block_type == "equation":
                rich_text = f"$$\n{access['expression']}\n$$"
            elif block_type == "child_page":
                rich_text = f"@{access['title']}"
            elif block_type == "link_to_page":
                rich_text = "".join([part["plain_text"] for part in get_page(
                    access['page_id'])["properties"]["Page"]["title"]])
            elif block_type == "table":
                table_rows = get_children(block["id"])["results"]
                rows = []
                for row in table_rows:
                    rows.append(
                        f"| {' | '.join([''.join([c['plain_text'] for c in cell]) if cell else '' for cell in row['table_row']['cells']])} |")
                rows.insert(
                    1, f"| {' | '.join(['---' for _ in range(access['table_width'])])} |")
                rich_text = "\n".join(rows)
            else:
                continue
        feed.append(
            "\n".join([(' ' * layer * 4) + line for line in rich_text.split("\n")]))
        if block["has_children"]:
            print("Go inside ", block_type)
            feed += to_md(block["id"], layer + 1)
    return feed


def handler(pd: "pipedream"):
    data = pd.steps["trigger"]["event"]["body"]["data"]
    props = data["properties"]
    page_id = data["id"]
    page_title = "".join([t["plain_text"] for t in props["Page"]["title"]])
    links = {}
    if props["Project"]["relation"]:
        links["project"] = "".join([t["plain_text"] for t in get_page(
            props["Project"]["relation"][0]["id"])["properties"]["Name"]["title"]])
    if props["Areas"]["relation"]:
        links["area"] = "".join([t["plain_text"] for t in get_page(
            props["Areas"]["relation"][0]["id"])["properties"]["Name"]["title"]])
    if props["Resources"]["relation"]:
        links["resource"] = "".join([t["plain_text"] for t in get_page(
            props["Resources"]["relation"][0]["id"])["properties"]["Name"]["title"]])

    feed = to_md(page_id, 0)
    feed = [f"Title: {page_title}", str(links)] + feed
    final = "\n".join(feed)
    print(final)

    return final


has_rich_text = [f"heading_{i}" for i in range(
    1, 4)] + ["to_do", "bulleted_list_item", "numbered_list_item", "toggle", "code", "paragraph", "callout", "quote"]

type_2_md = {
    "heading_1": "#",
    "heading_2": "##",
    "heading_3": "###",
    "to_do": "- [ ]",
    "bulleted_list_item": "-",
    "toggle": "-",
    "quote": ">"
}

special_2_md = [
    "numbered_list_item",
    "code",
    "callout",
    "paragraph",
]

callout_template = ["<aside>", "</aside>\n"]
