#!/usr/bin/env bash
#
# Copyright (c) nexB Inc. http://www.nexb.com/ - All rights reserved.
#

set -e

base_name=GoReSym-3.0.1
bin_dir=../../src/go_inspector/bin

cd lib-src/

rm -rf $base_name
tar -xf $base_name.tar.gz

cd $base_name/

echo Build GoReSym
# Static, stripped and reproducible executables, cross-compiled for each supported Linux arch.
# The pinned toolchain is downloaded and checked against the Go checksum database if needed.
export GOTOOLCHAIN=go1.27.5 CGO_ENABLED=0 GOOS=linux
GOARCH=amd64 go build -trimpath -buildvcs=false -ldflags="-s -w" -o $bin_dir/GoReSym_lin
GOARCH=arm64 go build -trimpath -buildvcs=false -ldflags="-s -w" -o $bin_dir/GoReSym_lin_arm64
# Fail when an executable differs from the checksum recorded in its ABOUT file
for name in GoReSym_lin GoReSym_lin_arm64; do
    echo "$(sed --quiet 's/^checksum_sha256: //p' $bin_dir/$name.ABOUT)  $bin_dir/$name" | sha256sum --check
done
cd ..
echo Done building GoReSym

rm -rf $base_name/
