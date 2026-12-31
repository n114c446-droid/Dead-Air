import pathlib,unreal,json
p=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\dialogue_scene\prepare_scene.py')
ROOT=p.parent;E=unreal.EditorAssetLibrary;T=unreal.AssetToolsHelpers.get_asset_tools();dur=json.loads((ROOT/'audio_durations.json').read_text(encoding='utf-8'))
s=p.read_text(encoding='utf-8')
exec(s[s.index('parent=E.load_asset'):],globals())
