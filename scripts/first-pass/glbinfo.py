import json, struct, sys
for path in sys.argv[1:]:
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    print(path, len(d), "bytes")
    print(" nodes:", len(j["nodes"]))
    for nd in j["nodes"]:
        if nd["name"].startswith("Wheel") and "mesh" not in nd:
            print("  ", nd["name"], nd.get("translation"), nd.get("rotation"), [j["nodes"][c]["name"] for c in nd.get("children", [])])
    for nd in j["nodes"]:
        if "BrakePad" in nd["name"]:
            print("  ", nd["name"], nd.get("translation"), nd.get("rotation"))
    print(" materials:", [(m["name"], m.get("alphaMode", "OPAQUE"), "tex" if "baseColorTexture" in m.get("pbrMetallicRoughness", {}) else "", "2s" if m.get("doubleSided") else "") for m in j["materials"]])
    print(" images:", [(i.get("name"), i.get("mimeType"), j["bufferViews"][i["bufferView"]]["byteLength"]) for i in j.get("images", [])])
    tri = 0
    sets = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            tri += j["accessors"][p["indices"]]["count"] // 3
            sets.add(tuple(sorted(k for k in p["attributes"])))
    print(" triangles (unique meshes):", tri, "attribute sets:", sets)
    print(" root nodes:", [j["nodes"][i]["name"] for i in j["scenes"][0]["nodes"]][:60])
