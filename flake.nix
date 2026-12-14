{
  description = "us-restricted-parties: load and coverage-check the US restricted-party lists (DoD 1260H, Section 889, FCC Covered List, UFLPA, BIOSECURE)";

  inputs.nixpkgs.url = "https://flakehub.com/f/NixOS/nixpkgs/0.1";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
      version = let
        lines = nixpkgs.lib.splitString "\n" (builtins.readFile ./src/us_restricted_parties/__init__.py);
        found = builtins.filter (m: m != null) (map (builtins.match "__version__ = \"([^\"]+)\".*") lines);
      in
      builtins.head (builtins.head found);
    in
    {
      packages = forAllSystems (pkgs: rec {
        us-restricted-parties = pkgs.python3Packages.buildPythonApplication {
          pname = "us-restricted-parties";
          inherit version;
          pyproject = true;
          src = ./.;
          build-system = [ pkgs.python3Packages.hatchling ];
          pythonImportsCheck = [ "us_restricted_parties" ];
          meta = {
            description = "us-restricted-parties: load and coverage-check the US restricted-party lists (DoD 1260H, Section 889, FCC Covered List, UFLPA, BIOSECURE)";
            homepage = "https://github.com/Mattbusel/us-restricted-parties";
            license = pkgs.lib.licenses.mit;
            mainProgram = "us-restricted-parties";
          };
        };
        default = us-restricted-parties;
      });
    };
}
