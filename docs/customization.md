# Customization contract (draft)

Installed HPM skills are immutable defaults. Project-level shared rules may live in .hpm/rules.md or the configured authoritative project instructions document; personal preferences remain client-local. Shared project rules override defaults only within allowed policy. Personal preferences cannot override shared acceptance, security or provider bindings. Do not copy secrets into either layer. Preserve overrides on upgrades. Unknown or conflicting settings require explicit resolution. Automated resolver and migration tooling are not implemented.
