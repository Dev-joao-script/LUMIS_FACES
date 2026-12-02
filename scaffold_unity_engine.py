import os
import shutil

UNITY_DIR = r"c:\Users\theho\OneDrive\Desktop\fft_unity"
SRC_ASSETS = r"c:\Users\theho\OneDrive\Desktop\fft_pc_engine\assets\ui"
SRC_MOCKUP = r"c:\Users\theho\OneDrive\Desktop\fft_pc_engine\web_viewer\assets_mockup"

def setup_directories():
    dirs = [
        "ProjectSettings",
        "Assets/Scripts/Core/Rules",
        "Assets/Scripts/Core/Jobs",
        "Assets/Scripts/Core/Items",
        "Assets/Scripts/UI/Menus",
        "Assets/Scripts/UI/Common",
        "Assets/Scripts/Battle/Map3D",
        "Assets/Scripts/Battle/Units",
        "Assets/Scripts/Platform",
        "Assets/Art/UI/MockupSlices",
        "Assets/Art/UI/Icons",
        "Assets/Art/UI/Busts",
        "Assets/Art/Sprites",
        "Assets/Art/Materials"
    ]
    for d in dirs:
        p = os.path.join(UNITY_DIR, d)
        os.makedirs(p, exist_ok=True)
    print("Diretorios Unity scaffolded com sucesso.")

def copy_art_assets():
    # Copy mockup slices
    dest_mockup = os.path.join(UNITY_DIR, "Assets/Art/UI/MockupSlices")
    if os.path.exists(SRC_MOCKUP):
        for f in os.listdir(SRC_MOCKUP):
            src_f = os.path.join(SRC_MOCKUP, f)
            if os.path.isfile(src_f):
                shutil.copy2(src_f, os.path.join(dest_mockup, f))
        print("Mockup slices copiadas.")

    # Copy icons & busts
    if os.path.exists(SRC_ASSETS):
        icons_src = os.path.join(SRC_ASSETS, "item_icons")
        if os.path.exists(icons_src):
            dest_icons = os.path.join(UNITY_DIR, "Assets/Art/UI/Icons")
            for f in os.listdir(icons_src):
                shutil.copy2(os.path.join(icons_src, f), os.path.join(dest_icons, f))
            print("Icones de itens copiados.")

        busts_src = os.path.join(SRC_ASSETS, "busts")
        if os.path.exists(busts_src):
            dest_busts = os.path.join(UNITY_DIR, "Assets/Art/UI/Busts")
            for f in os.listdir(busts_src):
                src_f = os.path.join(busts_src, f)
                if os.path.isfile(src_f):
                    shutil.copy2(src_f, os.path.join(dest_busts, f))
            print("Bustos de personagens copiados.")

def write_project_files():
    # 1. Solution file
    sln_content = """Microsoft Visual Studio Solution File, Format Version 12.00
# Visual Studio Version 17
VisualStudioVersion = 17.0.31903.59
MinimumVisualStudioVersion = 10.0.40219.1
Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "Assembly-CSharp", "Assembly-CSharp.csproj", "{E8D7F6E5-A4B3-4C2D-1E0F-9A8B7C6D5E4F}"
EndProject
Global
	GlobalSection(SolutionConfigurationPlatforms) = preSolution
		Debug|Any CPU = Debug|Any CPU
		Release|Any CPU = Release|Any CPU
	EndGlobalSection
	GlobalSection(ProjectConfigurationPlatforms) = postSolution
		{E8D7F6E5-A4B3-4C2D-1E0F-9A8B7C6D5E4F}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{E8D7F6E5-A4B3-4C2D-1E0F-9A8B7C6D5E4F}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{E8D7F6E5-A4B3-4C2D-1E0F-9A8B7C6D5E4F}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{E8D7F6E5-A4B3-4C2D-1E0F-9A8B7C6D5E4F}.Release|Any CPU.Build.0 = Release|Any CPU
	EndGlobalSection
EndGlobal
"""
    with open(os.path.join(UNITY_DIR, "FFT_Tactics_Engine.sln"), "w", encoding="utf-8") as f:
        f.write(sln_content)

    # 2. Csproj file
    csproj_content = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>netstandard2.1</TargetFramework>
    <LangVersion>9.0</LangVersion>
    <Nullable>enable</Nullable>
    <RootNamespace>FFT.Tactics</RootNamespace>
    <AssemblyName>Assembly-CSharp</AssemblyName>
    <GenerateAssemblyInfo>false</GenerateAssemblyInfo>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="Assets/**/*.cs" />
  </ItemGroup>
</Project>
"""
    with open(os.path.join(UNITY_DIR, "Assembly-CSharp.csproj"), "w", encoding="utf-8") as f:
        f.write(csproj_content)

    # 3. ProjectVersion.txt
    pv_content = "m_EditorVersion: 2022.3.20f1\nm_EditorVersionWithRevision: 2022.3.20f1 (e3c79a1f28b4)\n"
    with open(os.path.join(UNITY_DIR, "ProjectSettings", "ProjectVersion.txt"), "w", encoding="utf-8") as f:
        f.write(pv_content)

    print("Solution (.sln) e Csproj gerados com sucesso.")

if __name__ == "__main__":
    setup_directories()
    copy_art_assets()
    write_project_files()
