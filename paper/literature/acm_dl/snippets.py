import sys,re
CATS={"K2 counterfactual":r"revert|withdraw|remov(e|ing) (the |each |a )?(change|hunk|edit)|apply(ing)? (a |the )?subset|subset of (the )?changes|delta debugging|re-?run|execute[sd]? (the )?test",
      "K4 dependency":r"dependen|compil(e|ation) (error|fail)|well-?formed|build fail|closure",
      "K5 goal/preserve":r"regression test|all (the )?tests|preserv|passing tests|existing tests|break|side.?effect|held-?out",
      "K8 guarantee":r"guarantee|theorem|proof|sound(ness)?|1-minimal|minimal(ity)?|optimal|correctness of (the|our)"}
for f in sys.argv[1:]:
    pages=open(f,errors="ignore").read().split("\f")
    print("#####",f)
    for c,rx in CATS.items():
        n=0
        for pi,pg in enumerate(pages,1):
            for line in pg.split("\n"):
                if re.search(rx,line,re.I) and n<7:
                    print(f"  [{c}] p{pi}: {line.strip()[:170]}"); n+=1
