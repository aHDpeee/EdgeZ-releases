# Audio Visualizer

Display a mirrored spectrum along one or both short edges while approved audio is active.

## First try

1. Open the plugin and choose playback first. Start while playing ordinary audio, then use Stop in the plugin to clear the strips.
2. Adjust edge placement, bar size and frequency range in the plugin settings. Use a separate explicit microphone start only if you want ambient sound.

## Access and limits

Playback depends on Android's output mix and may be silent on some routes or protected media. Microphone requires its own package and Android approvals; Android shows the microphone indicator. Playback auto-start requires a separate grant. The plugin does not save audio or expose raw samples. Lock or source loss stops it.
