{ pkgs ? import ./nix {} }:

pkgs.mkShell {
  packages = [
    (pkgs.mkGoEnv { pwd = ./.; })
    pkgs.gomod2nix
    pkgs.niv
  ];
}
