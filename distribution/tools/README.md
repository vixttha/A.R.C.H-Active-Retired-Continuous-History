# Internal helper

arch_core.py is an optional Python standard-library helper used by the development tests. It is not a public CLI, installer, authentication mechanism or Git writer. The caller must bind repository identity, authority and the current canonical head independently. The helper returns record and view content without modifying the input or host repository. Its schemas and record fields are implementation candidates; the distribution is not approved.
