# v3 attempt 3 pre-seal replay

This immutable copy records the first eligible attempt-3 execution before the
platform ToolManifest snapshot status was finalized from
`pending_v3_platform_tool_result_signer` to
`sealed_v3_platform_tool_result_signer`. The scanner implementation, frozen
manifest, fixtures, labels, and trust root were identical; only the final
snapshot status changed. Because that status is part of the snapshot hash and
therefore the pre-run report binding, this run is retained separately and the
same 80-case replay was performed again against the sealed snapshot. The
final attempt-3 artifacts under `history/v3-attempt-3/` are the release
receipt's authoritative run.
