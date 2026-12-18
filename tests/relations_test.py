import os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from relations import NLI,choose,validate_argument,fragments
from build_atlas import dynamics,graph,layout
import numpy as np
m=NLI(os.environ.get('ATLAS_NLI_DIR'))
samples=[
("El arte generativo puede reemplazar por completo la creatividad humana.","El arte generativo nunca podrá reemplazar por completo la creatividad humana.","contradiction"),
("Todas las fotografías de la colección fueron tomadas en México.","Every photograph in the collection was taken in Mexico.","equivalence"),
("La mujer lee un libro en la biblioteca.","Una mujer está leyendo.","entailment"),
("La fotografía es una imagen fija.","El piano tiene ochenta y ocho teclas.","uncertain"),
("Todos los mamíferos respiran aire.","Las ballenas respiran aire.","uncertain"), # demonstrate limitation
]
scores=m.predict([p for a,b,_ in samples for p in [(a,b),(b,a)]])
for i,(a,b,want) in enumerate(samples):
    pa,pb=scores[2*i:2*i+2];kind,direction,score=choose(pa,pb);assert kind==want,(kind,want)
    if kind=='entailment':assert direction=='ab'
    print(kind,pa,pb)
a="The study shows that daily practice improves piano technique."
b="Daily piano practice should be encouraged because it improves technique."
obj={"type":"support","direction":"ab","evidence_a":a,"evidence_b":b,"reason":"Explicit claim and justification"}
assert validate_argument(obj,a,b,'a','b')["from"]=='a'
assert validate_argument(obj|{"evidence_a":"Fabricated evidence."},a,b,'a','b') is None
assert validate_argument(obj|{"type":"influence"},a,b,'a','b') is None
assert validate_argument(obj|{"type":"extension","reason":"The two passages are unrelated."},a,b,"a","b") is None
assert validate_argument(obj|{"type":"complementarity","evidence_a":a,"evidence_b":a},a,a,"a","b") is None
a2="A photograph preserves traces of the absent body.";b2="A field recording preserves traces of absent voices."
assert validate_argument(obj|{"evidence_a":a2,"evidence_b":b2},a2,b2,'a','b') is None
e={"weight":.95,"relations":[{"type":"affinity","source":"e5","score":.95},{"type":"contradiction","source":"nli","score":.99}]}
d=dynamics(e);assert d['repulsion']>d['attraction']>0
v=np.array([[1.,0],[.999,.01]])
data=[dict(id="a",manual=[],reject=[],typed=[{"target":"b","type":"reference","note":"source"}]),dict(id="b",manual=[],reject=[])]
edges=graph(data,v);assert len(edges)==1 and edges[0]["editorial"][0]["from"]=="a"
data[1]["reject"]=["a"];assert graph(data,v)==[]
print("PASS: real multilingual NLI, abstention, directional relation, signed force, editorial precedence, evidence and cue rejection")
