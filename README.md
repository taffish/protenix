# Protenix

Protenix predicts three-dimensional biomolecular structures from prepared molecular inputs.

Protenix is developed by the [Protenix project](https://github.com/bytedance/Protenix). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `protenix` · `2.0.0-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/protenix/2.0.0-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/protenix) and [GHCR](https://github.com/taffish/protenix/pkgs/container/protenix).

**[Installation](#installation) · [Data and Databases](#data-and-databases) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

Protenix 2.0.0 provides a Linux amd64 CLI for structure prediction and preprocessing. Name a command after the launcher.

- **Software** — `protenix` is the default and blocks implicit model downloads during prediction. `protenix-upstream` exposes the original CLI with upstream download behavior.
- **Assets** — `protenix-download-assets` fetches separate models, common data and optional databases. `protenix-check-assets` checks a prepared cache. The default model is `protenix_base_default_v1.0.0`.

When precomputed alignments are absent, the default settings can send queries to a remote service. Inference targets NVIDIA GPUs. CPU fallback is slow and lacks CUDA-only kernels.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`.

```sh
taf update
taf install protenix 2.0.0-r1
```

## Data and Databases

<details>
<summary>Models</summary>

The Protenix 2.0.0 software release and the selected model checkpoint are
separate identities. Upstream 2.0.0 still uses
`protenix_base_default_v1.0.0` as its CLI default, so the TAFFISH helper does the
same. The app also recognizes the model names documented by upstream,
including `protenix-v2`, the 2025-06-30 base model, constraint, mini, tiny, ESM,
and ISM variants.

Choose another model during preparation and prediction:

```sh
taf-protenix protenix-download-assets \
  --model protenix_mini_default_v0.5.0

taf-protenix protenix-check-assets \
  --model protenix_mini_default_v0.5.0

taf-protenix protenix pred \
  -i input.json \
  -o predictions \
  -n protenix_mini_default_v0.5.0 \
  --use_msa false
```

Model files remain hosted and controlled by upstream. A listed model is not a
promise that every upstream object endpoint is continuously available. In
particular, release validation is anchored to the stable default v1 checkpoint;
the helper reports any upstream HTTP or size failure for other variants rather
than silently accepting a partial file. ESM and ISM variants require additional
multi-gigabyte language-model checkpoints, which the helper includes when those
models are selected.

</details>

<details>
<summary>MSA, Templates, and Search Databases</summary>

Protein MSA generation uses an MSA service. The app passes through
`MMSEQS_SERVICE_HOST_URL` so a user or site can select an upstream-compatible
service:

```sh
MMSEQS_SERVICE_HOST_URL=https://your-service.example \
  taf-protenix protenix msa -i proteins.fasta -o msa-out
```

This path is not offline unless the selected service is local. For offline
prediction, either disable MSA with `--use_msa false` or provide precomputed MSA
paths in the input JSON according to the upstream input-format documentation.

Template and RNA MSA preprocessing require local sequence databases in addition
to HMMER and Kalign. Download the official Protenix search bundle into the same
cache:

```sh
cd "$HOME/.local/share/taffish/models/protenix/2.0.0"
taf-protenix protenix-download-assets \
  --no-model \
  --skip-common \
  --search-database
taf-protenix protenix-check-assets \
  --no-model \
  --skip-common \
  --search-database \
  --data-root .
```

The official search archive is about 30.7 GB compressed and needs substantial
additional space while downloading and extracting. Upstream does not publish a
checksum for this archive in its release metadata; the helper verifies the
published byte size and checks the four required extracted FASTA files. The
bundle is optional for plain JSON conversion and no-template/no-RNA inference.
Those paths still require the common CCD files listed above.

The full upstream training dataset is different from this search bundle and is
about 1.5 TB. It is neither downloaded by the helper nor supported as a bundled
TAFFISH asset.

</details>

## Quick Start

Use `structure.pdb` with the common CCD files already prepared; this conversion does not need a model checkpoint.

```sh
taf-protenix-v2.0.0-r1 protenix json  --input structure.pdb  --out_dir json-out  --altloc first
```

Check `json-out/` for the converted Protenix JSON file.

## Usage

Show TAFFISH app help:

```sh
taf-protenix --help
```

Show upstream CLI help and version:

```sh
taf-protenix -- --help
taf-protenix -- --version
taf-protenix protenix pred --help
```

Convert a PDB or mmCIF structure to Protenix JSON after preparing the common
CCD data; this path does not require a model checkpoint:

```sh
taf-protenix protenix json \
  --input structure.pdb \
  --out_dir json-out \
  --altloc first
```

Prepare only the common files for conversion:

```sh
taf-protenix protenix-download-assets --no-model
taf-protenix protenix-check-assets --no-model
```

Run prediction after preparing the cache:

```sh
taf-protenix protenix pred \
  --input input.json \
  --out_dir predictions \
  --model_name protenix_base_default_v1.0.0
```

Run a strictly offline no-MSA prediction when the input does not contain
precomputed MSA paths:

```sh
taf-protenix protenix pred \
  --input input.json \
  --out_dir predictions \
  --model_name protenix_base_default_v1.0.0 \
  --use_msa false
```

Generate protein MSA data with the configured service:

```sh
taf-protenix protenix msa \
  --input proteins.fasta \
  --out_dir msa-out \
  --msa_server_mode protenix
```

Run full preprocessing after installing the optional local search database:

```sh
taf-protenix protenix prep \
  --input input.json \
  --out_dir prepared-out
```

The exact output layout and model-specific flags are defined by upstream. Use
the subcommand help for the installed 2.0.0 interface before scripting a run.

### Command Mode

TAFFISH automatic command mode treats the first non-option argument as an
executable inside the image. Protenix subcommands are not standalone
executables, so use the explicit upstream command:

```sh
taf-protenix protenix pred ...
taf-protenix protenix json ...
taf-protenix protenix prep ...
```

Do not use `taf-protenix pred ...`; TAFFISH would look for an executable named
`pred`. Use `taf-protenix -- --help` when passing an option-leading argument to
the default `protenix` command.

Packaged helper commands are separate executables and can be selected directly:

```sh
taf-protenix protenix-download-assets --help
taf-protenix protenix-check-assets --help
taf-protenix python -c 'import protenix; print(protenix.__version__)'
```

### Preparing Inference Assets

The image contains no checkpoints or common chemical-component data. The
default helper prepares:

```text
checkpoint/protenix_base_default_v1.0.0.pt   about 1.48 GB
common/components.cif                       about 491 MB
common/components.cif.rdkit_mol.pkl         about 142 MB
common/clusters-by-entity-40.txt             about 22 MB
common/obsolete_release_date.csv
common/obsolete_to_successor.json
common/release_date_cache.json               about 13 MB
```

The default set is about 2.15 GB. The helper binds the stable default model and
all common files to exact byte sizes and SHA256 checksums. Other upstream model
variants are available through `--model`; where upstream does not publish a
checksum, the helper performs a size check instead.

#### Personal cache

Prepare the first standard personal path:

```sh
mkdir -p "$HOME/.local/share/taffish/models/protenix/2.0.0"
cd "$HOME/.local/share/taffish/models/protenix/2.0.0"
taf-protenix protenix-download-assets
taf-protenix protenix-check-assets
```

The download helper writes to its current working directory by default. The
TAFFISH wrapper then discovers this path and mounts it read-only at
`/opt/protenix-data` for predictions.

Inspect the plan without downloading:

```sh
taf-protenix protenix-download-assets --dry-run
taf-protenix protenix-download-assets --list-models
```

Run a full checksum validation explicitly:

```sh
taf-protenix protenix-check-assets \
  --data-root "$HOME/.local/share/taffish/models/protenix/2.0.0"
```

Use `--quick` only when a repeated check should skip hashing the large files.
Use `--load-checkpoint` for the heavier validation that deserializes the chosen
checkpoint with PyTorch.

#### Shared or global cache

The wrapper searches these paths in order when no explicit path is set:

```text
$HOME/.local/share/taffish/models/protenix/2.0.0
$HOME/.cache/taffish/protenix/2.0.0
/usr/local/share/taffish/models/protenix/2.0.0
/opt/taffish/models/protenix/2.0.0
```

Prepare a shared path while it is your current working directory, then make it
readable by all intended users:

```sh
mkdir -p /shared/taffish/models/protenix/2.0.0
cd /shared/taffish/models/protenix/2.0.0
taf-protenix protenix-download-assets
taf-protenix protenix-check-assets --data-root .
```

Select a nonstandard cache explicitly:

```sh
TAFFISH_PROTENIX_DATA_PATH=/shared/taffish/models/protenix/2.0.0 \
  taf-protenix protenix-check-assets

TAFFISH_PROTENIX_DATA_PATH=/shared/taffish/models/protenix/2.0.0 \
  taf-protenix protenix pred -i input.json -o predictions --use_msa false
```

Automatic mounts are read-only so a prediction cannot mutate a curated model
cache. Disable discovery and supply backend-specific mounts when site policy
requires manual control:

```sh
TAFFISH_PROTENIX_AUTO_MOUNT=0 \
TAFFISH_DOCKER_RUN_ARGS="-v /shared/protenix:/opt/protenix-data:ro" \
  taf-protenix protenix-check-assets
```

Use `TAFFISH_PODMAN_RUN_ARGS` for Podman or
`TAFFISH_APPTAINER_RUN_ARGS="--bind /shared/protenix:/opt/protenix-data:ro"`
for Apptainer.

#### Offline transfer

On a networked machine, prepare and validate the cache, transfer the complete
directory to the offline host, then select it with
`TAFFISH_PROTENIX_DATA_PATH`. Both prediction and cache validation can then run
with container networking disabled.

The guarded `protenix` command refuses prediction when required assets are
missing instead of triggering upstream's implicit download. This is the default
TAFFISH behavior. `TAFFISH_PROTENIX_ALLOW_DOWNLOAD=1` restores the upstream
behavior explicitly, but it also requires network access and a writable
`PROTENIX_ROOT_DIR`; the helper workflow above is preferred.

### Upstream Documentation

- [Protenix repository](https://github.com/bytedance/Protenix)
- [v2.0.0 release](https://github.com/bytedance/Protenix/releases/tag/v2.0.0)
- [Training and inference instructions](https://github.com/bytedance/Protenix/blob/v2.0.0/docs/training_inference_instructions.md)
- [Input JSON format](https://github.com/bytedance/Protenix/blob/v2.0.0/docs/infer_json_format.md)
- [Supported models](https://github.com/bytedance/Protenix/blob/v2.0.0/docs/supported_models.md)
- [MSA and template pipeline](https://github.com/bytedance/Protenix/blob/v2.0.0/docs/msa_template_pipeline.md)
- [Kernel configuration](https://github.com/bytedance/Protenix/blob/v2.0.0/docs/kernels.md)

### TAFFISH help

```sh
taf-protenix-v2.0.0-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/protenix/2.0.0-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

| Input | Meaning | Notes |
| --- | --- | --- |
| Protenix JSON | Sequences, ligands, covalent bonds, optional MSA/template paths, and seeds | Follow the pinned upstream JSON schema and examples |
| PDB or mmCIF | Existing structure for `protenix json` | Requires common CCD files, but no checkpoint |
| Protein FASTA | Input accepted by `protenix msa` | Requires an MSA service |
| Asset cache | Checkpoint, common files, and optional search database | Mounted read-only at `/opt/protenix-data` for normal runs |

Prediction writes model-specific result directories containing predicted
structures, confidence data, and run metadata. Conversion writes one Protenix
JSON file per input structure. Preprocessing writes updated JSON and MSA or
template artifacts under the chosen output directory. Consult the installed
subcommand help and pinned upstream manual for exact 2.0.0 filenames.

## Technical Details

Release: [v2.0.0-r1](https://github.com/taffish/protenix/tree/v2.0.0-r1) · [Package manifest](https://github.com/taffish/protenix/blob/156837ed71cf9d47f4b9e9775298dad6ed65adc2/taffish.toml) · Image: `ghcr.io/taffish/protenix:2.0.0-r1`

<details>
<summary>Package overview</summary>

`protenix` packages [Protenix](https://github.com/bytedance/Protenix) for
TAFFISH.

Package identity:

- name: `protenix`
- command: `taf-protenix`
- kind: `tool`
- version: `2.0.0-r1`
- license: Apache-2.0
- upstream: <https://github.com/bytedance/Protenix>

</details>

<details>
<summary>What This App Packages</summary>

This app builds Protenix 2.0.0 from the upstream `v2.0.0` source archive and
installs the unified upstream CLI, Python modules, CUDA-enabled PyTorch 2.7.1,
cuEquivariance, Triton, HMMER, and Kalign. It is an inference and input
preprocessing runtime for protein and other biomolecular structure prediction.

Model checkpoints, chemical component data, search databases, and training
datasets are deliberately external. Two TAFFISH helper commands make the
inference cache explicit and reusable instead of letting the first prediction
silently download large files.

</details>

<details>
<summary>Scope</summary>

This app supports:

- `protenix pred` / `protenix predict` model inference from Protenix JSON
- `protenix json` / `protenix tojson` conversion from PDB or mmCIF to JSON
- `protenix msa` protein MSA generation through a configured MSA service
- `protenix mt` / `protenix msatemplate` MSA and template preprocessing
- `protenix prep` / `protenix inputprep` protein MSA, template, and RNA MSA
  preprocessing
- the upstream Python API and source tree
- local, shared, or manually mounted inference assets
- optional NVIDIA GPU access for Docker, Podman, and Apptainer

This release is not a self-contained Protenix training appliance. The upstream
training source remains available under `/opt/protenix/source`, but the roughly
1.5 TB training dataset, PostgreSQL service, CUDA compiler toolchain, and
CUTLASS source are not included. The optional DeepSpeed-CUTLASS triangle
attention implementation therefore is not supported by this slim inference
image.

</details>

<details>
<summary>Container Contents</summary>

- `protenix`: guarded upstream CLI; prevents accidental model downloads
- `protenix-upstream`: unguarded upstream CLI used internally
- `protenix-download-assets`: prepare common data, checkpoints, and optional
  local search databases
- `protenix-check-assets`: validate an existing cache
- `python` / `python3` / `torchrun`: upstream Python and distributed runtime
- `deepspeed`: installed upstream dependency; its CUTLASS JIT kernel is outside
  this release's supported runtime scope
- `hmmsearch`, `hmmbuild`, `jackhmmer`, `nhmmer`, `hmmalign`: HMMER tools used
  by MSA, template, and RNA searches
- `kalign`: sequence alignment helper used by preprocessing
- `/opt/protenix/source`: pinned upstream source, examples, scripts, and docs
- `/opt/protenix/share/python-packages.txt`: resolved Python package inventory
- `/opt/protenix/share/system-packages.tsv`: Debian runtime package inventory

</details>

<details>
<summary>Installation notes and alternatives</summary>

Install this release from TAFFISH Hub:

```sh
taf update
taf install protenix
```

Install the exact release:

```sh
taf install protenix 2.0.0-r1
```

To test a local source checkout instead:

```sh
taf install --from .
```

</details>

<details>
<summary>GPU, Memory, and Platform</summary>

This release declares native `linux/amd64` only. Protenix 2.0.0 pins Triton
3.3.1 and CUDA 12 Python packages whose upstream binary distribution is x86-64.
The wrapper therefore declares `--platform linux/amd64` for Docker and Podman.
An arm64 host may use amd64 emulation for help, conversion, and inspection, but
that is not native arm64 support.

Protenix inference is designed for NVIDIA GPUs. By default,
`TAFFISH_PROTENIX_GPU=auto`; the wrapper adds GPU access only when the host
appears to be a Linux NVIDIA environment:

```text
Docker:    --gpus all
Podman:    --device nvidia.com/gpu=all
Apptainer: --nv
```

Force or disable app-managed GPU flags:

```sh
TAFFISH_PROTENIX_GPU=1 taf-protenix protenix pred ...
TAFFISH_PROTENIX_GPU=0 taf-protenix protenix json ...
```

The host needs a compatible NVIDIA driver and a configured container GPU
runtime. The image carries CUDA-enabled Python libraries, not a host driver.
Apple Silicon does not expose Metal/MPS to this amd64 Linux CUDA container.

Docker and Podman receive an 8 GB shared-memory limit by default. Override it
for local or cluster policy:

```sh
TAFFISH_PROTENIX_SHM_SIZE=16g taf-protenix protenix pred ...
```

Upstream reports that memory use rises sharply with input token count; production
runs should follow the upstream inference-cost table and tune chunking or model
size rather than assuming a small fixed requirement.

The image sets `LAYERNORM_TYPE=torch`. This uses upstream's documented native
PyTorch LayerNorm path and avoids compiling a custom CUDA extension at first
run. Default cuEquivariance and Triton dependencies remain installed. CPU-only
experiments require explicit Torch kernels and FP32 settings. A packaging
acceptance run completed a 20-residue, no-MSA prediction with one cycle, one
diffusion step, and one sample under amd64 emulation, but production inference
is still expected to use a compatible NVIDIA GPU.

</details>

<details>
<summary>Boundaries</summary>

- The image does not contain model weights or databases.
- A valid cache proves file integrity, not scientific prediction quality.
- Protein MSA generation can contact a remote service.
- Search-database preparation is optional and large.
- Native arm64, Apple GPU, and non-NVIDIA GPU inference are not supported.
- Full training, fine-tuning data preparation, and the optional
  DeepSpeed-CUTLASS kernel are outside this release's supported scope.
- TAFFISH does not reinterpret model confidence as experimental validation.

</details>

<details>
<summary>Testing</summary>

The package smoke test is independent and offline. It covers:

- wrapper and upstream version/help identity
- all five upstream CLI command families
- core Python imports for Protenix, PyTorch, RDKit, Biotite, Gemmi, DeepSpeed,
  and Triton
- pinned cuEquivariance package versions and GPU native-library presence without
  requiring `libcuda.so.1` in the index runner
- HMMER and Kalign executable availability
- deterministic asset-helper planning and missing-cache validation
- refusal of an implicit model download
- real single-residue PDB-to-Protenix-JSON conversion with a deliberately
  minimal smoke-only CCD fixture

These automated checks validate packaging and a real preprocessing path. A
separate packaging acceptance test mounted the validated default checkpoint and
common cache read-only, disabled networking and MSA, loaded all 368.48 million
model parameters strictly, and produced both a predicted CIF and summary
confidence JSON for a 20-residue protein. That deliberately reduced CPU test is
evidence for the real model path, but not for GPU integration, production-scale
performance, or scientific accuracy on representative complexes.

</details>

## Troubleshooting

- `refusing an implicit network download`: prepare or mount the model/common
  cache, then run `protenix-check-assets`.
- `TAFFISH_PROTENIX_DATA_PATH does not exist`: create the path or unset the
  variable so standard discovery can run.
- MSA requests fail offline: use precomputed MSA paths or `--use_msa false`.
- Template or RNA preprocessing reports missing databases: install the optional
  search bundle and verify it with `--search-database`.
- GPU is unavailable: configure NVIDIA support for the selected backend or set
  `TAFFISH_PROTENIX_GPU=0` for non-inference commands.
- Out of memory: use a smaller model, fewer samples/steps, or upstream chunking
  controls; increase shared memory only when `/dev/shm` is the actual limit.

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: Apache-2.0.

TAFFISH app packaging is licensed under Apache-2.0.

Upstream Protenix code and model parameters are also Apache-2.0. Cite the
upstream work as requested by its authors:

> Zhang Y, Gong C, Sun J, et al. Protenix-v2: Broadening the Reach of
> Structure Prediction and Biomolecular Design. bioRxiv. 2026.
> <https://doi.org/10.64898/2026.04.10.717613>

Bundled third-party packages retain their own license terms. In particular,
the NVIDIA CUDA and cuEquivariance binary wheels are not relicensed as part of
this Apache-2.0 app; their packaged `LICENSE` and `Third_party_attr.txt` files
remain installed in the image and should be reviewed for the intended use and
redistribution context.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
