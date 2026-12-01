# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT
#
# RFC 166 (pkgs/by-name) compatible Nixpkgs derivation for sciverify.
# Note: nixpkgs provides `z3-solver` by wrapping `pkgs.z3` without pip dist-info,
# so `pythonRelaxDepsHook` removes only the metadata requirement while runtime
# Z3 resolution and `pythonImportsCheck` enforce real Z3 linkage.
{
  lib,
  buildPythonPackage,
  setuptools,
  pythonRelaxDepsHook,
  numpy,
  z3-solver,
  pytestCheckHook,
  src ? ../..,
}:

buildPythonPackage rec {
  pname = "sciverify";
  version = "0.3.1";
  pyproject = true;

  inherit src;

  build-system = [ setuptools ];

  nativeBuildInputs = [ pythonRelaxDepsHook ];
  pythonRemoveDeps = [ "z3-solver" ];

  dependencies = [
    numpy
    z3-solver
  ];

  nativeCheckInputs = [ pytestCheckHook ];

  # examples/quickstart_audit.py is not part of the built wheel; covered in repo CI.
  disabledTests = [ "test_quickstart_example_script_runs_cleanly" ];

  pythonImportsCheck = [
    "sciverify"
    "sciverify.ast_tautology"
    "sciverify.decimal_shadow"
    "sciverify.engine"
    "sciverify.scientific_mutator"
    "sciverify.z3_synthesizer"
    "z3"
  ];

  meta = {
    description = "Adversarial verification engine breaking circular validation in AI-assisted scientific Python software";
    homepage = "https://github.com/shady-ismail/sciverify";
    changelog = "https://github.com/shady-ismail/sciverify/blob/v${version}/CHANGELOG.md";
    license = lib.licenses.mit;
    mainProgram = "sciverify";
    platforms = lib.platforms.unix;
  };
}
