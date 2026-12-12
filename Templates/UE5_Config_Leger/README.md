# Templates de configuration UE5 légère (`Templates/UE5_Config_Leger/`)

Responsable : **David**

Ces fichiers appliquent les contraintes de la feuille de route (GPU intégrés, paramètres modestes, Lumen et Ray Tracing désactivés) :
- `DefaultEngine.ini` : désactive Lumen GI (`r.DynamicGlobalIlluminationMethod=0`), Lumen Reflections (`r.ReflectionMethod=0`), Ray Tracing (`r.RayTracing=False`), Virtual Shadow Maps (`r.Shadow.Virtual.Enable=0`), Nanite (`r.Nanite.ProjectEnabled=False`) et passe l'anti-aliasing sur FXAA (`r.AntiAliasingMethod=1`).
- `DefaultScalability.ini` : réduit la charge post-process, ombres et pool de textures (600 Mo) pour rester stable avec 2 Go VRAM / GPU intégré.

## Application après création du projet Third Person
Copier les sections de `DefaultEngine.ini` dans `UE5_Project/<NomProjet>/Config/DefaultEngine.ini` (en fusionnant avec `[/Script/Engine.RendererSettings]` s'il existe déjà), puis copier `DefaultScalability.ini` dans `UE5_Project/<NomProjet>/Config/`.
