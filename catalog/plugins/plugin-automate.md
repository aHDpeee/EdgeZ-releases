# Automate Bridge

Run one of your own named Automate flows from EdgeZ without exposing arbitrary flows or payloads.

## First try

1. Copy the URI of a flow you control from Automate and add a name in the plugin's KDL configuration.
2. Review the exact run-flow target and invoke it with that name. Check the execution in Automate itself.

## Access and limits

Requires Automate and reviewed automation commands. Named broadcasts must match a deliberately configured receiver. Optional search and inbound routes require separate review. An accepted dispatch does not mean the flow finished.
