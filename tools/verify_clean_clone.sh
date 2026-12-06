#!/usr/bin/env bash
# Host-side test: clone the repository fresh, build the Docker image and run the quick reproduction.
#   tools/verify_clean_clone.sh <git-url> [branch]
set -e
URL=${1:?usage: verify_clean_clone.sh <git-url> [branch]}; BR=${2:-project4}
W=$(mktemp -d /tmp/ekfrio_verify.XXXX); echo "work dir: $W"
git clone --branch "$BR" "$URL" $W/pkg
cd $W/pkg && git submodule update --init --recursive
mkdir -p $W/data
docker build -t ekfrio:verify docker/
docker run --rm -v $W/pkg:/ws/src/EKF-RIO-TC -v $W/data:/data \
  -v verify_build:/ws/build -v verify_devel:/ws/devel -v verify_logs:/ws/logs \
  ekfrio:verify bash -c "/ws/src/EKF-RIO-TC/tools/reproduce.sh quick"
echo "results in $W/data"
