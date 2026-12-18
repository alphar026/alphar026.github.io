# An Unfinished Cartography — multirelational cartography / v7

## Installation / deployment

1. Back up the current repository (or create a branch). Extract this ZIP at repository root, not as a nested directory. Keep hidden files and directories, including `.github/workflows/atlas.yml` and `.pages.yml`. Do not overwrite your own entries with the sample introduction entries if you have edited them online.
2. Remove a legacy `.nojekyll` if present. In GitHub **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**. The included workflow runs on main pushes and manual dispatch; it computes relationships, records changed states in git, builds Jekyll, deploys Pages. The repository must allow the workflow's contents/pages write permissions. If a concurrent push rejects the bot commit, rerun the workflow against main (it checks out main, not an obsolete commit).
3. Open [Pages CMS](https://app.pagescms.org), grant access to the repository and select main. Commit/publish an entry; wait for the workflow to finish. Settings for the website text and opt-in social links are unchanged. The ZIP contains a genuine initial graph for the five existing illustrative entries, not the fictional demo.
4. All files under assets/atlas are generated. Preserve them when upgrading after initial deployment. Do not copy a preview's fictional archive into the public repository.

## Upgrade from v6 (or earlier)

Back up the repository; replace `assets/cartography.js`, `assets/style.css`, `index.html`, `scripts/`, `.github/workflows/atlas.yml`, `.pages.yml` and this development document. Preserve your edited `_data/profile.yml`, personal media, collections, and the entire existing `assets/atlas/` folder. The graph builder reads version-3 states without modifying them and records a new version-4 graph from current public entries. Do not replace production history with the packaged example states. For a brand-new installation only, extract the full ZIP. This is a Jekyll site: double-click the separately delivered standalone HTML preview, not Jekyll's unbuilt `index.html`.

## Multirelational architecture (v7)

### 1. Retrieval and evidence
- E5 multilingual-small (existing quantized pinned ONNX) embeds title, summary, semantic description, transcript and published Markdown. Content similarity uses cosine, threshold 0.84, up to five nearest neighbors per entry before symmetrization; this is candidate retrieval, not a universal relationship search.
- For each neural edge, the evidence selector samples up to ten real contiguous text fragments per entry, splitting on sentence/newline boundaries, deduplicating and limiting long fragments to overlapping windows of 80 words. It selects the most similar fragment pair by E5 cosine. Evidence whitespace is normalized. No claim is made that one pair captures the entire works.
- `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli`, revision `8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c`, quantized ONNX weights, 12-layer multilingual Transformer encoder, hidden size 768, 12 attention heads, fine-tuned on MNLI/XNLI. It runs as a cross-encoder in both directions, with 256-token truncation, softmax output and per-pair CPU evaluation (avoids variation from dynamic INT8 quantization across unrelated batch members).
- Contradiction requires both directional contradiction scores >= 0.85. Bidirectional entailment requires both entailment scores >= 0.90 (labeled equivalence as **estimated textual equivalence**, not proof). Directional entailment requires entailment >= 0.90 and the reverse neutral score >= 0.60. All other cases abstain (`uncertain`) and retain affinity. Thresholds are conservative engineering choices, not calibrated probabilities or validated philosophy benchmarks.
- Every inferred edge stores the two literal evidence fragments, the three-class distributions in both directions, source and relation type. Scores are model estimates; E5 cosine is not a probability.

### 2. Bounded argument mining
- `Qwen/Qwen2.5-1.5B-Instruct-GGUF`, pinned revision `91cad51170dc346986eccefdc2dd33a9da36ead9`, Q4_K_M quantization (about 1.11 GB). It runs locally in llama.cpp b5435 via a loopback-only HTTP server on CPU; no secret or paid service. The runner downloads both pinned files and verifies SHA-256 hashes.
- Default GitHub Actions build evaluates at most **8 previously unevaluated unresolved evidence pairs per changed state**, prioritizing argumentative cues, then cosine. It asks for support, opposition, analogy, complementarity, extension, reference or uncertainty, plus direction, verbatim evidence from both passages and a brief justification. Only exact normalized quotes from both passages, permitted labels, valid directions and explicit argument/reference cues (when required) pass structural validation.
- The LLM is small and imperfect. Its labels remain `llm_suggestion`, not adjudicated facts. An analogy may be misclassified, quotations may be correct but the inference wrong, and the system cannot establish true causal or historical relations. The optional proposals receive weaker coupling than curated or NLI edges. Null/invalid results are cached as abstentions. There is no exhaustive argument mining or autonomous fact-checking.
- A curator can add typed links to arbitrary public entries using Pages CMS **Curated relations**, optionally citing a source in Evidence or source. For influence, a source note is required; an editorial note is a recorded attribution, not an automated proof. Explicitly rejected links override both automatic and curated relations.
- Unchanged content/model versions do not create extra snapshots (hence each publish is not rerun unnecessarily). Argument cache and proposal ledger preserve accepted proposals/abstentions across subsequent builds; a changed passage gets a new cache key. `assets/atlas/argument-proposals.json` contains the current relevant proposal records; snapshots preserve prior results. Rebuilds with `ATLAS_ARGUMENTS=false` avoid running Qwen; retained exact-passage proposals can still appear.
- Optional local alternative: start Ollama and install a named instruction model, then invoke `python scripts/build_atlas.py --argument-model qwen3:4b`; the installed model digest is recorded. This adapter is included but the bundled validated default is Qwen2.5 GGUF, not the Ollama alternative.

### 3. Signed temporal graph and geometry
Each edge may contain multiple labels with their own provenance, evidence and direction. Affinity remains even when two texts contradict. Attraction, repulsion and growth coefficients are separate; contradictions/opposition increase rest separation, local shear and outward field divergence; entailment/equivalence/support increase attraction; analogy, extension, influence and references contribute to directional channels and growth. Internally aggregated tensions change local vortex dynamics even when two entries share a representative site. A bounded group of real typed entry-level traces marks selected relations, with fine red dashes for tension, muted colored curves for other types and small direction marks. No artificial category labels or playback buttons were added to the cover. Graph and motion run entirely in Canvas 2D; no model runs in the browser.

**Explore connections** discloses the relation types, sources, scores and supporting passages. It filters by type and displays up to 30 relationships per selected type, without imposing a legend on the art. The automatic chronological cycle and graphite inscriptions remain. Earlier graphs are reconstructed using the current renderer; they are not original screen recordings.

### 4. Cost and deployment
GitHub Actions uses CPU only. E5 and mDeBERTa weights (~113 MB and ~323 MB), tokenizers and the 1.11 GB Qwen model are downloaded and cached on the builder, never served to visitors or committed in the ZIP. The argument step is deliberately bounded, and inference is offline relative to page visits. For large or high-frequency archives, actual Actions minutes and costs depend on content size/caching; set repository Actions variable `ATLAS_ARGUMENTS=false` to use E5+NLI only. Model download requires external access on the build runner. Do not commit the cache/model binaries.

### 5. Reproducible runs
```sh
pip install -r scripts/requirements.txt
# NLI only (cross-platform)
python scripts/build_atlas.py
# Full automatic pipeline, Linux x86_64, CPU
bash scripts/run_atlas.sh
# Disable generative analysis
ATLAS_ARGUMENTS=false bash scripts/run_atlas.sh
# Actual-model test
python tests/relations_test.py
```
Use `ATLAS_MODEL_DIR` and `ATLAS_NLI_DIR` to point to local ONNX model/tokenizer directories for offline neural tests. Run `tests/demo_large.py` in a separate output directory for fictional growth; never place its output in the production archive. The previous site continues to work with historical v3 snapshots.

**Privacy:** the graph stores excerpts of public posts, not only titles. Published text, earlier snapshots, proposal ledger and git history remain public even after a post is removed. Never publish private material. Evidence is text/description/transcript, not raw image or audio embeddings.

## Polycentric art direction (v6)

- Display-level reprojection of the stored semantic coordinates normalizes variance in both directions, preserves local density differences, and applies a skew-dependent oblique orientation. It is a nonlinear artistic projection, not a literal distance-preserving visualization or a modification of the neural embeddings.
- Representative sites are selected by spatial coverage (up to 24); focal vortices are selected by semantic mass, internal and external graph degree, and spatial separation (up to 7). All archive entries contribute to representation, and all recorded edges contribute to dynamics. Only salient links and selected geometrical faces are rendered to avoid a uniform mesh.
- Semantic springs preserve link-dependent rest lengths rather than pulling all points to a common center; local repulsion, anchored positions and unequal fields prevent the previous central collapse. Local sink/rotation/shear depend on cohesion, graph degree, cell pressure and Lorenz dynamics.
- Each Lorenz state is projected using independently oriented local axes and tilt. Anisotropic nonstationary fields produce open/closed trajectories, directional channels and localized vortices. This is a two-dimensional artwork with varied projections, not a volumetric 3D renderer.
- Voronoi boundaries and Delaunay faces are derived from the evolving sites (shared bisectors and an empty-circumcircle check); differential-growth fronts couple back into the fields. The rendered planes are selectively emphasized real geometric faces.
- Color, stroke weights, negative space, and uneven concentrations are deliberate editorial decisions inspired by Kandinsky, without recreating a specific painting. Historical graphite layers have lower opacity than v5. Historic states are reconstructed with the current renderer, so archived graph data remain intact while their visual expression changes.
- The larger standalone study uses 351 fictional sample entries in five stages (5, 30, 110, 220, 351) with real CPU neural and bounded generative inference plus explicitly identified fictional editorial links. It is not a record of Carlos's publications.

## Temporal palimpsest

- The homepage continuously cycles from the first recorded state to the present. At the present, the live field remains visible for a few seconds, then the complete composition (including graphite layers) dissolves into the first recorded state. This repeats without user action or playback buttons. An archive with only one recorded state remains animated without manufacturing historical changes.
- At each transition, the outgoing artwork is rendered on a transparent offscreen canvas, recolored graphite, and held at its original coordinates. The new scene fades in while the previous one fades to graphite. All layers use the original coupled simulation, rather than separate decorative shapes.
- Earlier inscriptions become progressively more subtle; only the active scene retains the Kandinsky-inspired palette. The active scene is the whole selected archive state, so entries that survive in it remain represented in color as well.
- Up to eight representative states are played in each automatic cycle (seven historic layers plus the active one). Short archives play all states. Larger archives are sampled in chronological index order from first to last to bound the opening performance and visual density. The full recorded index always remains directly navigable through the timeline.
- Manual scrubbing reconstructs missing earlier inscriptions at a deterministic simulation frame (86), retains only states earlier than the selected date, and resumes the automatic cycle from the chosen date. Playback controls and the extra memory count are removed; the chronological slider and semantic connection disclosure remain. Reduced-motion preferences open the present directly with static historical layers. Hidden/offscreen canvases suspend animation until visible again.
- The historic inscription is a reconstruction from each saved graph and deterministic seed, not an archived image of a past visitor's actual screen. The simulated frames are generated in the browser; no new model or external API is used.

## Content editing
Use Research, Writing, Photography, Poetry and Music. Writing can hold book or film reviews (Format); Music can hold recordings. Upload media into assets/media; use the displayed path in audio/video. For image/voice/music semantics, provide a description or transcript. The model consumes the actual text, transcript, description and title; it does not analyze the raw visual or acoustic signal. Only `published: true` entries are analyzed and displayed. The repository is public: unpublished material and historical git content are not private. Social links are disabled until explicitly enabled.

- Connections: entry file path, e.g. `_poetry/introduction.md`, to make an explicit Obsidian-style link.
- Rejected connections: exact entry paths; these override automatic and manual links in either direction.
- A neural relationship is an inference, not a proof. View cosine, NLI, argument suggestions and curated evidence in Explore connections. No cloud API key or GPU needed.
- Dates on entries describe content; the chronology dates describe when the archive state was recorded.

## Implementation
- Quantized multilingual E5-small at pinned model revision `614241f622f53c4eeff9890bdc4f31cfecc418b3` (ONNX, CPU, 384 dimensions). Chunked mean pooling and unit-normalized embeddings. Cached text hashes prevent unnecessary inference.
- Cosine threshold 0.84 and up to 5 candidates per entry, symmetrized; explicit links and exclusions take precedence. This threshold is an initial editorial choice and may be tuned.
- Complete archive graph, semantic projection and sparse spring layout. On canvas, up to 24 semantic representative sites selected by farthest-point coverage. Every entry contributes to a site mass and centroid, and every relation contributes to inter-site or intra-site intensity. This is a bounded aggregation, not an individual-node simulation for thousands of entries.
- Bounded Voronoi cells (half-plane clipping), Delaunay dual (shared Voronoi edges), Lorenz strange attractors (RK4), spring forces, differential growth (repulsion, smoothing, expansion, point insertion), velocity field and advected streamlines/particles. Coupling: Voronoi pressure affects attractor dynamics; dual and semantic forces change sites; attractors and growth affect the velocity field; fields advect growth and particles; particle flux modifies site circulation. No generative image inference runs in the browser.
- History saves a separate graph JSON only if content or model version changes. First state records the observed 5-entry archive, not a fabricated reconstruction of earlier commits. Future successfully processed builds record modifications, additions and removals. Several commits coalesced into one Actions build may yield one recorded state. Each state stores semantic edges, coordinates and deterministic seed. Opening it reinitializes the simulation; it is not a recording of every historical animation frame.
- History and visible metadata remain in git, even after an entry is removed. If a title or historical state must be erased, edit the relevant generated state and consider git history separately. Never upload material requiring privacy.
- Browser fetches the index and only the selected or sampled historical states, with bounded local caches. The index is revalidated when the page opens. Rendering stops outside viewport/hidden tabs, limits pixel ratio, and respects reduced-motion preference. Model weights and embedding cache are not served by Pages.
- Fonts are self-hosted, with SIL OFL license files under assets/fonts.

## Prior-version validation
The 2026-12-17 development run executed the actual pinned ONNX model on CPU. The five existing entries generated 7 semantic connections. Fictional demo: 5 → 12 → 21 → 30 entries, with 69 links in final state; no-op rebuild, removal, manual link and rejection assertions passed. Cross-language paraphrase scored 0.893; unrelated SQL sentence scored 0.763. Chromium desktop and mobile tests passed (motion, pause, historical selection, origin, current, reduced-motion, no JavaScript exceptions, no horizontal overflow). The v4 Chromium regression checks autoplay and graphite accumulation. The v5 regression verifies successive unattended cycles, a full-composition dissolve, absence of playback controls, memory reset between cycles, automatic continuation after scrubbing, and static reduced motion. The v6 Chromium regression verified all five large-demo states, persistent graphite layers, continuous restart, no playback controls, static reduced motion and no JS exceptions. GitHub Actions deployment, live Pages CMS integration and physical phone performance have not been executed here.

## Local generation
```shell
python -m pip install -r scripts/requirements.txt
python scripts/build_atlas.py
python tests/demo.py /tmp/cartography-demo
```
Use GitHub Actions to build, or install Jekyll locally and use `jekyll serve`. The separately delivered standalone HTML does not need Jekyll, Internet or a model download. It is a visual study with fictional growth and real computed edges; category links show demo lists rather than complete individual articles.

## v7 CPU validation (December 17, 2026, Mexico local date)

- Executed the actual pinned E5 and quantized mDeBERTa on CPU and Qwen2.5 Q4_K_M through the pinned llama.cpp server. On the Spanish creative-art contradiction test, mDeBERTa returned contradiction estimates 0.991153 / 0.995768 in the two directions; a Spanish/English photographic collection paraphrase returned entailment 0.964901 / 0.992029; directional reading proposition returned forward entailment 0.989465 / reverse neutral 0.998231. The unrelated photography/piano pair and the mammal/whale world-knowledge example abstained. These are measured model outputs, not calibrated guarantees.
- Qwen correctly proposed support on the daily piano practice argument and a cross-modal visual/music analogy. It also made mistakes (e.g. treating mere topical affinity as support, duplicate passages as complementarity, and explicitly unrelated material as extension). The pipeline rejects identical evidence, requires exact quotations and direction, applies conservative argumentative/reference and justification checks, and labels retained output as unverified proposals. The guard checks were exercised with real outputs and invalid test fixtures; this is not a benchmark of exhaustive argument classification.
- The final standalone fictional archive is 5 → 30 → 110 → 220 → 351 entries, with 1,179 unique edges in the final graph; 1,178 have E5 affinity, one is explicitly manually connected. NLI yielded 20 fragment-equivalence, 2 directional entailment and 1 contradiction labels in that final state. Two genuine Qwen proposals (one analogy, one support) and three fictional editorial annotations remain after validation. Multiple labels may coexist on a single edge. Repetition in synthetic examples is not evidence of real-world model accuracy.
- The real sample site records a migration from its preserved five-entry prior state, not fictional future publications. A subsequent unchanged build was a no-op. History deletion/manual/rejected links, both-direction NLI, signed force, evidence and editorial precedence passed automated tests.
- Headless Chromium desktop/mobile regression passed: all five chronology states, historic graphite accumulation, uninterrupted automatic restart, no playback buttons, relation selection/evidence, reduced-motion setting and no JavaScript errors or horizontal overflow. The preview was opened directly as a local HTML file.
- GitHub-hosted deployment and live Pages CMS editing have not been exercised in the user's real repository. The automatic Linux bootstrap is supplied and has been checked for syntax; inference itself was run with the same pinned binaries locally. The full setup still requires GitHub Pages configured for GitHub Actions.
