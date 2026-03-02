import json
from translate_eng_to_kazakh import translate_to_kaz

with open("vocals.json", "r") as f:
    data = json.load(f)

# declare dict with Kazakh translations
kaz_dict = {
    "segments": []
}

for i, segment in enumerate(data['segments']):
    start_ms = int(segment['start'] * 1000)
    end_ms = int(segment['end'] * 1000)
    original_duration_ms = end_ms - start_ms
    text = segment['text']

    kaz_dict['segments'].append(segment.copy())

    try:
        # Translate
        text_in_kazakh = translate_to_kaz(text)
        kaz_dict['segments'][-1]['text_kazakh'] = text_in_kazakh

        print(f"Completed segment {i+1}/{len(data['segments'])}")
    except Exception as e:
        print(f"Skipping segment {i} due to error: {e}")

with open("kazakh_vocals.json", "w") as f:
    json.dump(kaz_dict, f, ensure_ascii=False, indent=2)

print("Done! All translations are stored in kazakh_vocals.json.")