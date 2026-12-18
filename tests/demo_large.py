"""Fictional archive study, with actual E5 inference; never publish as Carlos's work."""
from pathlib import Path
import datetime as dt, json, os, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_atlas import embed,snapshot,Encoder
from relations import Analyzer
from demo import DEMO
THEMES=[
("Memory and the absent body","absence, inhabited rooms, photographs as traces, bodily memory, grief and gestures","empty chairs|fragments of letters|a negative|an inherited photograph|the seam of a coat|an empty room|a voice message|a missing face|the old garden|light through a window|a family album|the unmade bed",40),
("Human-machine co-creation","generative artificial intelligence, children's illustration, preserving character identity, diffusion models, narrative image editing","a character sheet|latent representations|control of pose|visual consistency|an illustrator's sketch|reference conditioning|a clothing catalog|semantic editing|prompt attention|human agency|visual variation|collaborative design",45),
("Light, landscape and perception","photography, atmosphere, physical light, empty space, visual rhythms and perceptual encounters","dawn on a lake|white curtains|rain on windows|shadow of a tree|mountain fog|reflections in glass|a passing bus|empty beach|leaf silhouettes|the horizon|a night garden|a long exposure",30),
("Topologies and chaos","nonlinear dynamical systems, strange attractors, differential growth, graph topology, emergent geometry and vector fields","Lorenz system|bifurcations|Voronoi cells|a double pendulum|phase portraits|Delaunay triangulation|chaotic advection|reaction diffusion|a moving boundary|fluid vortices|a stochastic process|dynamical stability",38),
("Listening and resonance","sound art, music composition, timbre, polyphony, environmental field recording and acoustics","a church bell|distant rain|a sustained note|a chord progression|a train recording|the electric piano|room reverberation|counterpoint|low frequencies|tape hiss|a quiet field|a vibrating string",32),
("Botanical geometries","plants, branching, leaves, organic structures, morphology, time and seasons","a fern|moss|roots|a seed pod|a dried leaf|a flower bud|a branching tree|a vine|an orchid|a cactus|an old oak|a water lily",20),
("Color and abstraction","color perception, painting, graphic composition, geometric abstraction, the tension of line and point","yellow pigment|ultramarine|black circles|transparent red|a diagonal plane|asymmetric balance|a violet mark|colored shadows|a small triangle|a blue field|a color interval|an interrupted line",27),
("Language and translation","linguistic ambiguity, multilingual sentence representations, reading and translating poetry","a German idiom|a Greek verse|semantic similarity|polysemy|metaphor|an ambiguous sentence|a bilingual letter|rhythm of a phrase|a spoken word|a proper name|a lost translation|an etymology",16),
("Cinema and time","film criticism, cinematic temporality, montage, close-up and narrative form","a long take|a jump cut|an empty frame|a film score|a silent scene|an unreliable narrator|an off-screen voice|a repeated shot|a landscape shot|a dissolve|a fragment of dialogue|a final scene",19),
("Urban encounters","architecture, urban photography, motion, lived territory, the city as a social space","a metro corridor|an intersection|a concrete staircase|a market|a deserted street|a glass facade|a bridge|an apartment block|street typography|an open plaza|a tiled wall|a busy station",17),
("Astronomical and mathematical curiosities","cosmology, mathematical structures, numerical simulation, gravity and distant worlds","a stellar nursery|an elliptical orbit|a number sequence|a dark nebula|spectral lines|orbital resonance|an integral|a black hole|a lunar eclipse|a galactic cluster|a fractal boundary|a probability distribution",13),
("Literature and becoming","literary criticism, poetry, desire, philosophical encounters, rhizomes, memory and language","an unfinished poem|a diary entry|a borrowed book|a wandering character|a letter|a recurring metaphor|a line of flight|the sensation of time|a threshold|a narrative voice|a blank page|a translated poem",24),
]
CATS=['research','writing','photography','poetry','music']
MODES=['An observation','A study','A fragment','Notes','An encounter']
EXTRA=['A comparative investigation of how this subject changes through time.','A short reflection on its material and sensory qualities.','Attention to relationships, distinctions and unexpected affinities.','A close reading informed by its specific context.','An experiment in representing the subject through a different medium.']
def run(dest):
    dest.mkdir(parents=True,exist_ok=True)
    rows=list(DEMO); groups=[]
    for i,(theme,body,terms,n) in enumerate(THEMES):
        ts=terms.split('|'); group=[]
        for j in range(n):
            t=ts[j%len(ts)]; mode=MODES[(j//len(ts)+i)%len(MODES)]
            cat=CATS[(j*7+i*3+j//len(ts))%5]
            group.append((cat,f"{mode}: {t}",f"{theme}. {body}. Focus: {t}. {EXTRA[(j+i)%len(EXTRA)]}"))
        groups.append(group)
    # Interleave unequal communities, rather than introducing one topic at a time.
    while len(rows)<351:
        for group in groups:
            if group and len(rows)<351:rows.append(group.pop(0))
    # Purpose-built fictional test passages; not Carlos's views.
    rows[0]=("research","Generative art and creativity","Generative art can completely replace human creativity.")
    rows[4]=("writing","The limits of generative art","Generative art can never completely replace human creativity.")
    rows[5]=("research","Preserving visual identity","All consistent character illustrations preserve the identity of the character.")
    rows[9]=("writing","Character identity","Consistent character illustrations preserve the identity of the character.")
    rows[14]=("music","From sound to image","Polyphony organizes independent melodic voices in a single musical composition.")
    rows[17]=("writing","Kandinsky and the audible image","A composition can organize independent visual lines like the independent melodic voices of polyphony.")
    rows[10]=("photography","A collection made in Mexico","Todas las fotografías de la colección fueron tomadas en México.")
    rows[11]=("writing","Notes on the collection","Every photograph in the collection was taken in Mexico.")
    rows[15]=("photography","Reading in the library","La mujer lee un libro en la biblioteca.")
    rows[16]=("writing","An everyday gesture","Una mujer está leyendo.")
    rows[18]=("music","Practice and piano technique","The study shows that daily practice improves piano technique.")
    rows[19]=("writing","Why practice matters","Daily piano practice should be encouraged because it improves technique.")
    rows[24]=("research","Chaos and prediction","Sensitive dependence on initial conditions makes long-term prediction difficult in chaotic systems.")
    rows[25]=("writing","A counterpoint on chaos","Sensitive dependence on initial conditions does not make long-term prediction difficult in chaotic systems.")
    data=[]
    for j,(cat,title,body) in enumerate(rows):
        data.append(dict(id=f"_{cat}/study-{j+1:03}.md",title=title,category=cat,date=str(dt.date(2026,12,17)+dt.timedelta(days=j)),url=f"/{cat}/study-{j+1:03}/",text=title+'\n'+body,manual=[],reject=[],metadata={}))
    data[12]['manual']=[data[1]['id']]
    data[29]['reject']=[data[4]['id']]
    data[17]["typed"]=[{"target":data[14]["id"],"type":"analogy","note":"Fictional editorial example: both consider independent voices as compositional elements."}]
    data[9]["typed"]=[{"target":data[5]["id"],"type":"extension","note":"Fictional editorial annotation for the study."}]
    data[12]["typed"]=[{"target":data[1]["id"],"type":"reference","note":"Fictional editorial reference between two archive pieces."}]
    v=embed(data,dest/'large-demo-cache.json',os.environ.get('ATLAS_MODEL_DIR'))
    dates=['2026-12-21','2027-01-16','2027-04-06','2027-07-25','2027-12-02'];counts=[5,30,110,220,351]
    hist=[];states=[];previous=None
    analyzer=Analyzer(dest/'demo-relations-cache.json',lambda:Encoder(os.environ.get('ATLAS_MODEL_DIR')),os.environ.get('ATLAS_NLI_DIR'),os.environ.get('ATLAS_ARGUMENT_MODEL'),argument_limit=int(os.getenv("ATLAS_ARGUMENT_LIMIT","4")),proposal_path=dest/"proposal-ledger.json")
    for n,day in zip(counts,dates):
        previous=snapshot(data[:n],v[:n],previous,analyzer);states.append(previous)
        hist.append(dict(at=day+'T12:00:00Z',file=f'study-{n}.json',entries=n,edges=len(previous['edges'])))
        print(n,len(previous['edges']),flush=True)
    (dest/'large-demo-data.json').write_text(json.dumps(dict(index={'version':4,'history':hist},states=states),ensure_ascii=False))
if __name__=='__main__':run(Path(sys.argv[1]))
