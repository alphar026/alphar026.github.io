"""Generate fictional demo archive with genuine inference. Never touches live atlas."""
import sys, tempfile, pathlib, json, yaml, os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from build_atlas import build,read,entries,embed,graph
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEMO=[
("research","Latent spaces and identity","Generative image models and consistent character identity across transformations; diffusion networks."),
("photography","The shape of absence","Empty rooms, traces of bodies, the persistence of memory through light and shadow."),
("poetry","A grammar of absence","A poem about loss, the absent body, silence and the memory carried in a room."),
("music","Listening to silence","Field recordings of quiet rooms, reverberation and the memory of footsteps."),
("writing","On the rhizome","Deleuze and Guattari; nonhierarchical networks, multiplicities and lines of flight."),
("research","Graphemes and neural language","Multilingual sentence embeddings and semantic association in language models."),
("photography","Uncertain horizons","Urban fog, distant forests, the shifting boundary between visibility and disappearance."),
("poetry","El cuerpo recuerda","La memoria del cuerpo, la ausencia, el deseo y la habitación vacía."),
("music","Counterpoint in blue","Notes on polyphony, dissonance, point and line in musical composition."),
("writing","The image as encounter","A reflection on photographic ethics, seeing and the world beyond the frame."),
("research","Differential growth","Numerical modeling of biological surfaces, local repulsion and emergent forms."),
("photography","Botanical geometries","A series exploring branching leaves, organic boundaries, plant morphology and growth."),
("writing","Mnemosyne","An atlas of images, Aby Warburg and the migration of visual motifs across history."),
("poetry","Lines of flight","Fragments of a poem about becoming, multiplicity, movement and open territories."),
("music","A room in winter","Field recordings and soundscapes: distant rain, empty rooms, resonance and quiet."),
("research","Nonlinear dynamics","Lorenz strange attractors, chaos, bifurcation and unpredictable trajectories."),
("photography","Between light and matter","Long exposures, blurred gestures and unpredictable patterns left by moving bodies."),
("writing","Kandinsky and the audible image","The tension between color, geometric abstraction, musical rhythm and composition."),
("poetry","Cartas al agua","Versos sobre el río, la memoria, la transformación y aquello que nunca permanece."),
("research","Temporal topologies","Dynamic graphs, network evolution, semantic topology and changing relationships."),
("music","Mineral frequencies","An experiment in textures of sound, spectral synthesis and electronic resonances."),
("photography","Intervals","An archive of urban architecture, repetitions, voids and unexpected spatial intervals."),
("writing","What remains of a film","A review of a fictional film on remembering, absence and cinematic time."),
("poetry","Small cosmologies","A poem about gravity, the formation of stars and the solitude of distant worlds."),
("research","Computational color","Exploration of color spaces, perceptual distance and visual harmony."),
("writing","The agency of images","Reflections on human-machine co-creation, agency and generative image models."),
("music","Variations on a motif","Musical structures recurring in transformed arrangements, counterpoint and variation."),
("photography","The weather of things","A series about weather, material surfaces, changing seasons and traces of rain."),
("research","Voronoi territories","Spatial partitioning by nearest sites, Delaunay triangulation and neighborhood interactions."),
("poetry","A map without borders","A poem of intersecting paths, encounters, disjunctions and possible worlds."),
]
def run(dest,model_dir):
 dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  root=pathlib.Path(tmp);cache=dest/'demo-cache.json'
  for j,(category,title,body) in enumerate(DEMO):
   p=root/('_'+category)/f'example-{j+1:02}.md';p.parent.mkdir(exist_ok=True)
   meta={"title":title,"summary":body,"published":True,"date":f"2026-{1+j//3:02}-01"}
   if j==12:meta["connections"]=["_photography/example-02.md"]
   if j==29:meta["rejected_connections"]=["_writing/example-05.md"]
   p.write_text('---\n'+yaml.safe_dump(meta,allow_unicode=True)+'---\n'+body+'\n')
   if j+1 in (5,12,21,30):
    build(root,cache,model_dir,nli_dir=os.environ.get("ATLAS_NLI_DIR"),at={5:"2026-03-01T12:00:00Z",12:"2026-06-01T12:00:00Z",21:"2026-09-01T12:00:00Z",30:"2026-12-01T12:00:00Z"}[j+1])
  d=root/'assets/atlas';index=read(d/'index.json',{});states=[read(d/x['file'],{}) for x in index['history']]
  result={"index":index,"states":states}
  (dest/'demo-data.json').write_text(json.dumps(result,ensure_ascii=False))
  # unchanged rebuild does not create a snapshot; delete and edit actually do.
  original=len(index['history']);build(root,cache,model_dir,nli_dir=os.environ.get("ATLAS_NLI_DIR"))
  assert len(read(d/'index.json',{})['history'])==original
  p=root/'_poetry/example-30.md';p.unlink()
  build(root,cache,model_dir,nli_dir=os.environ.get("ATLAS_NLI_DIR"),at="2026-12-02T12:00:00Z")
  assert len(read(d/'index.json',{})['history'])==original+1
  assert len(read(d/read(d/'index.json',{})['history'][-1]['file'],{})['entries'])==29
  s=states[-1];edges={(e['a'],e['b']):e for e in s['edges']}
  assert any(e['kind']=='manual' for e in s['edges'])
  assert tuple(sorted(('_poetry/example-30.md','_writing/example-05.md'))) not in edges
  print("PASS: historical preservation, deletion, no-op, manual/rejected links; demo",len(s['edges']),"edges")
if __name__=='__main__':run(pathlib.Path(sys.argv[1]),os.environ.get('ATLAS_MODEL_DIR'))
