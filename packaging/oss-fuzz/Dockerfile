# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT

FROM gcr.io/oss-fuzz-base/base-builder-python@sha256:febf673cdf02b4bce82d4fcc62e3fefcb3a8699e120f89ed65337a7c47782daa
RUN git clone --depth 1 https://github.com/shady-ismail/sciverify.git $SRC/sciverify
WORKDIR $SRC/sciverify
RUN pip3 install --only-binary :all: --require-hashes --no-deps -r .clusterfuzzlite/requirements-fuzz.txt
COPY build.sh $SRC/
USER nobody
