import json

json_file = json.load(open('vocals.json')) 
for s in json_file['segments']:
    s.pop('words', None) 

json_file.pop('word_segments', None)

json.dump(json_file, open('vocals.json', 'w'), indent=2)