# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

FROM gcr.io/oss-fuzz-base/base-builder-python@sha256:febf673cdf02b4bce82d4fcc62e3fefcb3a8699e120f89ed65337a7c47782daa
COPY pyproject.toml README.md LICENSE $SRC/sciverify/
COPY sciverify/ $SRC/sciverify/sciverify/
COPY .clusterfuzzlite/ $SRC/sciverify/.clusterfuzzlite/
WORKDIR $SRC/sciverify
RUN pip3 install --only-binary :all: --require-hashes --no-deps -r .clusterfuzzlite/requirements-fuzz.txt
COPY .clusterfuzzlite/build.sh $SRC/
# ClusterFuzzLite compile writes /usr/lib/libFuzzingEngine.a and requires root in this ephemeral builder image; fuzzers execute in base-runner.
