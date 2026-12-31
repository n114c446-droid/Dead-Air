import unreal,pathlib
ROOT=pathlib.Path(r'C:\Users\ASUS\Documents\Codex\2026-11-24\new-chat-10\echo_system');E=unreal.EditorAssetLibrary;M=unreal.MaterialEditingLibrary;T=unreal.AssetToolsHelpers.get_asset_tools()
s=(ROOT/'prepare_echo.py').read_text(encoding='utf-8');a=s.index("path='/Game/UI/DeadAir/Echo/M_EchoExploration'");b=s.index("ap='/Game/UI/DeadAir/Echo/ATT_EchoFound'");exec(s[a:b],globals())
(ROOT/'material_inputs.txt').write_text(str(custom.get_editor_property('inputs')),encoding='utf-8')
