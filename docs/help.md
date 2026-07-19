protenix 2.0.0-r1

Purpose:
  Protenix biomolecular structure prediction and input preprocessing runtime.
  Model checkpoints and databases are external and explicitly mounted.

Usage:
  taf-protenix -- --help
  taf-protenix -- --version
  taf-protenix protenix COMMAND [OPTIONS]
  taf-protenix PACKAGED-COMMAND [OPTIONS]

Upstream commands:
  pred, predict        Predict structures from Protenix JSON.
  json, tojson        Convert PDB or mmCIF to Protenix JSON.
  msa                 Generate protein MSA data through an MSA service.
  mt, msatemplate     Run protein MSA and template preprocessing.
  prep, inputprep     Run protein MSA, template, and RNA preprocessing.

Packaged helpers:
  protenix-download-assets   Download common data, models, and optional DBs.
  protenix-check-assets      Validate a prepared asset cache.
  protenix-upstream          Unguarded upstream CLI for diagnostics.
  python, python3            Run the packaged Python environment.
  torchrun, deepspeed        Packaged distributed Python launchers.
  hmmsearch, hmmbuild,
  jackhmmer, nhmmer,
  hmmalign, kalign           MSA, template, and RNA preprocessing dependencies.

Examples:
  taf-protenix protenix json \
    --input structure.pdb --out_dir json-out --altloc first

  taf-protenix protenix pred \
    --input input.json --out_dir predictions \
    --model_name protenix_base_default_v1.0.0 --use_msa false

  taf-protenix protenix msa \
    --input proteins.fasta --out_dir msa-out \
    --msa_server_mode protenix

Command mode:
  Protenix subcommands are not standalone executables. Use:
    taf-protenix protenix pred ...
  Do not use:
    taf-protenix pred ...
  The latter asks TAFFISH to execute a program named pred.

Prepare a personal cache:
  mkdir -p "$HOME/.local/share/taffish/models/protenix/2.0.0"
  cd "$HOME/.local/share/taffish/models/protenix/2.0.0"
  taf-protenix protenix-download-assets
  taf-protenix protenix-check-assets

Inspect before downloading:
  taf-protenix protenix-download-assets --dry-run
  taf-protenix protenix-download-assets --list-models

Validate more deeply:
  taf-protenix protenix-check-assets --load-checkpoint

Default asset set:
  checkpoint/protenix_base_default_v1.0.0.pt
  common/components.cif
  common/components.cif.rdkit_mol.pkl
  common/clusters-by-entity-40.txt
  common/obsolete_release_date.csv
  common/obsolete_to_successor.json
  common/release_date_cache.json

  The default set is about 2.15 GB. Exact sizes and SHA256 checks are built
  into the helper. The software release is 2.0.0; the upstream default model
  remains protenix_base_default_v1.0.0.

Cache discovery order:
  $HOME/.local/share/taffish/models/protenix/2.0.0
  $HOME/.cache/taffish/protenix/2.0.0
  /usr/local/share/taffish/models/protenix/2.0.0
  /opt/taffish/models/protenix/2.0.0

Custom cache:
  TAFFISH_PROTENIX_DATA_PATH=/shared/protenix/2.0.0 \
    taf-protenix protenix-check-assets

  TAFFISH_PROTENIX_DATA_PATH=/shared/protenix/2.0.0 \
    taf-protenix protenix pred \
      -i input.json -o predictions --use_msa false

  Existing caches are mounted read-only at /opt/protenix-data. Set
  TAFFISH_PROTENIX_AUTO_MOUNT=0 and use backend run args for manual mounts.

Optional local search database:
  cd "$HOME/.local/share/taffish/models/protenix/2.0.0"
  taf-protenix protenix-download-assets \
    --no-model --skip-common --search-database
  taf-protenix protenix-check-assets \
    --no-model --skip-common --search-database --data-root .

  The official archive is about 30.7 GB compressed. It is needed for local
  template and RNA searches, not for JSON conversion or no-template inference.
  JSON conversion still requires the common CCD files; prepare them with:
    taf-protenix protenix-download-assets --no-model
    taf-protenix protenix-check-assets --no-model
  The full training dataset is separate, about 1.5 TB, and is not managed here.

Network boundaries:
  Prediction refuses missing assets instead of silently downloading them.
  TAFFISH_PROTENIX_ALLOW_DOWNLOAD=1 explicitly restores upstream downloads.
  Protein MSA generation uses a service unless precomputed MSA data is supplied.
  MMSEQS_SERVICE_HOST_URL selects an upstream-compatible MSA service.
  For offline prediction, provide MSA paths or use --use_msa false.

GPU and platform:
  Native platform: linux/amd64 only.
  Recommended runtime: Linux with an NVIDIA GPU and configured container GPU.
  TAFFISH_PROTENIX_GPU=auto is the default.
  TAFFISH_PROTENIX_GPU=1 forces backend GPU flags.
  TAFFISH_PROTENIX_GPU=0 disables app-managed GPU flags.
  TAFFISH_PROTENIX_SHM_SIZE=16g overrides the default 8g shared memory.

  arm64 hosts may inspect or convert through amd64 emulation, but this is not
  native arm64 support and Apple GPUs are not exposed to the Linux container.

  CPU inference is a slow fallback and must avoid CUDA-only kernels, for example:
    --dtype fp32 --trimul_kernel torch --triatt_kernel torch \
    --enable_fusion false --enable_tf32 false
  Production prediction should use a compatible NVIDIA GPU.

Runtime boundaries:
  The image supports inference, JSON conversion, MSA, template, and RNA
  preprocessing interfaces. It does not bundle models or databases.
  It uses upstream's PyTorch LayerNorm path. Default cuEquivariance and Triton
  dependencies are present; their CUDA extension loads only in an NVIDIA
  runtime. The optional DeepSpeed-CUTLASS JIT kernel is not supported.
  The full training environment and training data are outside this release.

Upstream help:
  taf-protenix protenix --help
  taf-protenix protenix pred --help
  taf-protenix protenix json --help
  taf-protenix protenix msa --help
  taf-protenix protenix mt --help
  taf-protenix protenix prep --help

Documentation:
  https://github.com/taffish/protenix#readme
  https://github.com/bytedance/Protenix/tree/v2.0.0/docs

Wrapper options:
  taf-protenix --help       Show this TAFFISH help.
  taf-protenix --version    Show TAFFISH wrapper version.
  taf-protenix --compile    Print generated shell code.
  taf-protenix -- --help    Pass --help to the default upstream command.
