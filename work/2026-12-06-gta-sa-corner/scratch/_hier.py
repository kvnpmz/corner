
import sys, json, struct
def tree(p):
    raw=open(p,'rb').read(); jlen=struct.unpack('<I',raw[12:16])[0]
    js=json.loads(raw[20:20+jlen])
    print("==",p)
    print(" scene roots:", js["scenes"][js.get("scene",0)]["nodes"])
    for si,sk in enumerate(js["skins"][:2]):
        print("  skin",si,"skeleton=",sk.get("skeleton"),"joints[0:3]=",sk["joints"][:3],"n=",len(sk["joints"]))
        # are any joints children of a node that has this skin?
        parent={}
        for i,n in enumerate(js["nodes"]):
            for c in n.get("children",[]): parent[c]=i
        skinned=[i for i,n in enumerate(js["nodes"]) if "skin" in n]
        print("  nodes with mesh+skin:", skinned, [js["nodes"][i].get("name") for i in skinned])
        for si2 in skinned:
            desc=set()
            stack=[si2]
            while stack:
                k=stack.pop()
                for c in js["nodes"][k].get("children",[]):
                    if c not in desc: desc.add(c); stack.append(c)
            inb=set(sk["joints"]) & desc
            print("   joints under skinned node %d (%s): %d of %d" % (si2, js["nodes"][si2].get("name"), len(inb), len(sk["joints"])))
        print("  first 4 nodes:", [(i,js['nodes'][i].get('name'), js['nodes'][i].get('children')) for i in range(min(4,len(js['nodes'])))])
tree(sys.argv[1]); tree(sys.argv[2])
