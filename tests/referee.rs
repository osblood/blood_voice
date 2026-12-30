// The referee of tests/compare.py: tinyasr itself, with the same questions as hvoice gets. referee.py puts it in place.
use std::time::Instant;

/// 16-bit WAV, one channel, 16 kHz.
fn wav(p: &str) -> Vec<f32> {
    let b = std::fs::read(p).unwrap();
    let mut i = 12;
    loop {
        let n = u32::from_le_bytes(b[i + 4..i + 8].try_into().unwrap()) as usize;
        if &b[i..i + 4] == b"data" {
            return b[i + 8..(i + 8 + n).min(b.len())].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]]) as f32 / 32768.0).collect();
        }
        i += 8 + n + (n & 1);
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let read = |p: &str| std::fs::read(p).unwrap();
    match a[1].as_str() {
        // words MODEL VAD SOUND LANG BEAM NAMES
        "words" => {
            let t0 = Instant::now();
            let mut m = tinyasr::Models::load(tinyasr::Files { asr: &read(&a[2]), vad: &read(&a[3]) }).unwrap();
            if let Ok(n) = std::env::var("REFEREE_THREADS") { m.set_threads(n.parse().unwrap()); }
            let load = t0.elapsed().as_millis();
            let x = wav(&a[4]);
            let t1 = Instant::now();
            let mut t = tinyasr::Transcription::new(&m, &a[5], a[6].parse().unwrap()).unwrap();
            let names: Vec<&str> = a[7].split(',').filter(|s| !s.is_empty()).collect();
            if !names.is_empty() { t.set_context_phrases(&names, tinyasr::DEFAULT_CONTEXT_SCORE); }
            t.push(&x);
            t.finish();
            for ws in t { for w in ws { println!("{:.2} {:.2} {}", w.start, w.end, w.text) } }
            eprintln!("load {load} ms, sound {} ms, words {} ms", x.len() / 16, t1.elapsed().as_millis());
        }
        // text MODEL VAD PARAGRAPHS LANG TEXT
        "text" => {
            let mut m = tinyasr::Models::load(tinyasr::Files { asr: &read(&a[2]), vad: &read(&a[3]) }).unwrap();
            m.set_para(Some(&read(&a[4]))).unwrap();
            println!("{}", m.para_format(&a[5], &std::fs::read_to_string(&a[6]).unwrap()));
        }
        // lang LID VAD LANGS SOUND...
        "lang" => {
            let mut m = tinyasr::lid::Model::from_bytes(&read(&a[2])).unwrap();
            m.set_vad(&read(&a[3])).unwrap();
            let langs: Vec<&str> = a[4].split(',').collect();
            for f in &a[5..] {
                match m.detect(&wav(f), &langs) { Some((l, p)) => println!("{l} {p:.4}"), None => println!("none 0") }
            }
        }
        _ => panic!("words, text or lang"),
    }
}
