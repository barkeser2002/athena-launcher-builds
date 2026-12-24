import { pickScreen, canShare, ScreenSender } from "../src/src/screenSender";
import * as player from "../src/src/screenPlayer";
const w = window as any;
w.player = player; w.log = [];
w.canShare = canShare;
w.go = async (q: any, sound: boolean) => {
  const s = await pickScreen(q, sound);
  const v = s.getVideoTracks()[0], a = s.getAudioTracks()[0];
  w.tracks = { video: v.getSettings(), audio: a ? a.getSettings() : null, label: v.label };
  w.sender = new ScreenSender(s, "ws://127.0.0.1:8755/push", q, { onInfo: (i) => (w.info = i), onEnd: (r) => w.log.push("end " + r) });
  return w.tracks;
};
