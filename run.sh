#!/usr/bin/env bash
# Builds one example if needed, then runs it.
#
#   ./run.sh spheres            present it
#   ./run.sh spheres --export   render every slide and write a pdf
set -e
cd "$(dirname "$0")"

example=${1:?usage: ./run.sh <example> [slope options...]}
shift

cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc)"

# --project_path gives the folder of the sources, so deck.yaml and the shaders
# are reloaded while the program runs, and the Tuner saves its values in the
# repository
./build/"$example"/"$example" --project_path "$example" "$@"
