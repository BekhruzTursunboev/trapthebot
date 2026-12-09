# Jingle Bells background music

`christmas_music.wav` plays the Jingle Bells chorus as bell tones, with no
vocals. The melody is by James Lord Pierpont. The historical sheet music is
[The One Horse Open Sleigh (1857), Library of Congress](https://www.loc.gov/item/2023812429/).
This is a newly rendered arrangement, not a downloaded commercial recording.

Earshot rendered one C5 glockenspiel tone:

```sh
earshot make "one glockenspiel note" --voice glockenspiel --pitch C5 --lufs -18 -o jingle-bell-note.wav
```

The renderer reported `note/glockenspiel`, C5, 4.67 seconds, -18 LUFS, clean.
The development script changes that sample's pitch and places it at the
chorus note times, at 100 beats per minute. It renders a 38.4-second mono WAV
with a peak of -16.5 dBFS and a short ending fade. The game plays it at 0.6
gain through macOS `afplay`. Actual loudness also depends on the laptop volume.
FFmpeg measured -31.8 LUFS integrated loudness and -16.4 dBFS true peak
before the additional 0.6 playback gain. There are no vocals or music-service calls. No listening model was available;
the notes, timing, peak and integrated loudness were checked computationally.

The Music button stops playback. Closing the game stops the audio process
and cancels its timer. Other operating systems can play the game silently.
