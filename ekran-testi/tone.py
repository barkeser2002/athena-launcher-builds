import io, math, struct, wave, winsound
b = io.BytesIO(); w = wave.open(b, 'wb'); w.setparams((1, 2, 44100, 0, 'NONE', ''))
w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(i * 440 * 2 * math.pi / 44100))) for i in range(44100 * 2)))
while True: winsound.PlaySound(b.getvalue(), winsound.SND_MEMORY)
