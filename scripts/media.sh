function convert-wav-to-mp3 {
	mkdir _conv
	mkdir _out

	# 1. Convert to same bitrate
	for f in *.wav; do ffmpeg -i $f -ar 44100 _conv/$f; done

	# 2. Combine wav files
	sox _conv/*.wav _out/all.wav


	# 3. Convert to MP3
	ffmpeg -i _out/all.wav -vn -ar 44100 -ac 2 -b:a 320k _out/final.mp3	
}

