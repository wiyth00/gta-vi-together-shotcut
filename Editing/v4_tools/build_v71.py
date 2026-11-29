"""Apply the V7.1 changes to the V7 project (see Editing/V7_1_NOTES.md).
Usage: build_v71.py <in.mlt> <out.mlt> [dissolve_start_frame=661]
Picture: five cuts moved onto the beat, logo reveal dissolves into the city glide earlier, slate shifted 20 frames earlier.
Frames are written as plain integers so there is no timecode rounding."""
import copy, sys, xml.etree.ElementTree as ET
SRC,DST=sys.argv[1],sys.argv[2]
T=ET.parse(SRC); root=T.getroot(); tractor=root.find("tractor")
def byid(i): return root.find(f"*[@id='{i}']")
def prop(el,name):
    for p in el.findall("property"):
        if p.get("name")==name: return p
    return None
D0,DL=int(sys.argv[3]) if len(sys.argv)>3 else 661,4   # dissolve start frame / length
# (producer, source in-frame, length) -- ends at frame 900 with the 30-frame logo hold
EDIT=[("clip0",92,59),("clip1",791,44),("clip2",1094,46),("clip3",2012,44),("clip4",1409,29),("clip14",2183,30),
 ("clip5",1467,41),("clip6",1669,43),("clip9",1052,42),("clip10",1589,29),("clip11",1140,28),("clip12",2132,30),
 ("clip13",2162,14),("clip7",1797,28),("clip15",2056,42),("clip16",2098,28),("clip17",2226,70),
 ("clip18",2296,D0-647),("clip18b",D0+1701,720-D0),("clip19",2421,90),("clip20",2640,60)]
v=byid("video"); kids=list(v); pos=next(i for i,e in enumerate(kids) if e.tag=="entry")
for e in [e for e in kids if e.tag=="entry"]: v.remove(e)
starts={}; f=0
for i,(p,sin,ln) in enumerate(EDIT):
    starts[p]=f; v.insert(pos+i,ET.Element("entry",producer=p,**{"in":str(sin),"out":str(sin+ln-1)})); f+=ln
v.insert(pos+len(EDIT),ET.Element("entry",producer="logo_hold",**{"in":"0","out":"29"})); assert f==870
v.find("property[@name='shotcut:name']").text="V1 — Picture edit (V7.1)"
# logo reveal -> city glide: the last 6 frames of the logo reveal fade out over the glide (qtblend opacity)
assert starts["clip18b"]==D0
c=copy.deepcopy(byid("clip18")); c.set("id","clip18_fade")
for ch in list(c):
    if ch.tag=="filter": c.remove(ch)
h=prop(c,"shotcut:hash"); 
if h is not None: c.remove(h)
prop(c,"shotcut:caption").text="Logo reveal tail (fades out over the glide)"
root.insert(list(root).index(tractor),c)
pl=ET.Element("playlist",id="logo_dissolve_track"); ET.SubElement(pl,"property",name="shotcut:video").text="1"
ET.SubElement(pl,"property",name="shotcut:name").text="V5 — Logo dissolve"
ET.SubElement(pl,"blank",length=str(D0)); ET.SubElement(pl,"entry",producer="clip18_fade",**{"in":str(D0+1649),"out":str(D0+1649+DL-1)})
ET.SubElement(pl,"blank",length=str(900-D0-DL)); root.insert(list(root).index(tractor),pl)
nt=len(tractor.findall("track")); tractor.insert(list(tractor).index(tractor.findall("track")[-1])+1,ET.Element("track",producer="logo_dissolve_track",hide="audio"))
tr=ET.SubElement(tractor,"transition",id="transition_logo_dissolve",out="899")
for k,val in (("a_track",0),("b_track",nt),("compositing",0),("distort",0),("rotate_center",0),("mlt_service","qtblend"),("always_active",1),
              ("rect",f"{D0}=0 0 3840 2160 1;{D0+DL-1}=0 0 3840 2160 0")):
    ET.SubElement(tr,"property",name=k).text=str(val)
# slate overlays follow the slate (source frame 2432 appears 11 frames after the slate starts)
s0=starts["clip19"]+11; n=810-s0
byid("slate_plate").find("property[@name='length']").text=str(n)
for pid,prod,sin in (("slate_patch_track","slate_plate",0),("slate_ps5_track","slate_ps5",2432)):
    p=byid(pid)
    for e in [e for e in p if e.tag in ("blank","entry")]: p.remove(e)
    ET.SubElement(p,"blank",length=str(s0)); ET.SubElement(p,"entry",producer=prod,**{"in":str(sin),"out":str(sin+n-1)}); ET.SubElement(p,"blank",length=str(900-810))
# audio bed + labels
bed=byid("bed"); prop(bed,"resource").text="Media/Trailer_Audio_Claude_Score_V7_1.wav"
prop(bed,"shotcut:caption").text="Claude score V7.1 — song stems + isolated trailer voices"
byid("audio_bed").find("property[@name='shotcut:name']").text="A1 — Claude score (song stems) + isolated trailer voices"
for p in tractor.findall("property"):
    if p.get("name")=="shotcut:projectNotes":
        p.text=("Grand Theft Auto VI Launch Trailer (Claude's Version), V7.1. Exactly 900 frames at 30 fps, 3840x2160. "
                "Music: studio track Flower In A Hurricane, reworked from Demucs stems (Editing/REMIX_NOTES.md, Editing/V7_1_NOTES.md). "
                "Voices: trailer dialogue and voiceover with the song subtracted, then cleaned with Demucs. "
                "The PlayStation bumper starts at 27.000 s with its own audio. Keep the Media folder beside this project.")
ET.indent(T,"  "); T.write(DST,encoding="utf-8",xml_declaration=True); print("wrote",DST,"slate overlays",s0,n)
