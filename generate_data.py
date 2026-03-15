from collections import Counter
from itertools import chain
import json

import requests

DATA_URL = "https://trueanon-vis-cb21724787f7.herokuapp.com/posts"

OUTPUT_JSON = "dataset.json"

if __name__ == "__main__":

    r = requests.get(DATA_URL)
    data = r.json()

    edge_list = []
    for post in data["posts"]:
        title = post["title"]
        if not post["tags"]:
            edge_list.append((title, "untagged"))
        for tag in post["tags"]:
            edge_list.append((title, tag))

    edge_counter = Counter(chain.from_iterable(edge_list))
    node_to_key = {k : i for i, (k, _) in enumerate(edge_counter.most_common())}

    node_data = []

    for post in data["posts"]:
        node_datum = {k : v for k, v in post.items() if k != "tags"}
        node_datum["category"] = "podcast"
        node_datum["size"] = 1.0
        node_datum["key"] = node_to_key[post["title"]]
        node_data.append(node_datum)

    for tag, count in data["tags"].items():
        node_datum = {}
        node_datum["size"] = count ** 0.5
        node_datum["category"] = "tag"
        node_datum["key"] = node_to_key[tag]
        node_datum["title"] = tag
        node_data.append(node_datum)

    tag = "untagged"
    node_data.append({
        "size": edge_counter[tag] ** 0.5,
        "category": "tag",
        "key": node_to_key[tag],
        "title": tag
    })

    indexed_edge_list = []
    for (source, target) in edge_list:
        indexed_edge_list.append([node_to_key[source], node_to_key[target]])

    network_data = {
        "nodes": node_data,
        "edges": indexed_edge_list
    }

    with open(OUTPUT_JSON, "w") as f:
        json.dump(obj = network_data, fp = f)