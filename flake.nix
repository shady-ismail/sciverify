# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT
{
  description = "SciVerify — Adversarial verification engine for scientific Python software";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/ac62194c3917d5f474c1a844b6fd6da2db95077d";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      packages = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
          sciverify = pkgs.python3Packages.callPackage ./packaging/nixpkgs/package.nix {
            src = self;
          };
        in
        {
          inherit sciverify;
          default = sciverify;
        });

      apps = forAllSystems (system: {
        default = {
          type = "app";
          program = "${self.packages.${system}.sciverify}/bin/sciverify";
        };
      });

      checks = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
          pkg = self.packages.${system}.sciverify;
        in
        {
          package = pkg;
          cli-smoke = pkgs.runCommand "sciverify-cli-smoke" {
            nativeBuildInputs = [ pkg pkgs.python3 ];
          } ''
            sciverify --help | grep -q "prove-fp64"
            sciverify prove-fp64 --min-power 53 > "$out"
            python3 -c 'import json, sys; d = json.load(open(sys.argv[1])); assert isinstance(d, dict) and len(d) > 0, d' "$out"
          '';
        });
    };
}
