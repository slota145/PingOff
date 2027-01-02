class_name ShaderWarm
extends RefCounted
## Prepares the shaders of a scene before its models are loaded. The engine compiles a new kind of material on its worker threads while the main thread
## holds a lock; when the workers are just then busy with pictures of models that came a moment earlier, everybody waits for everybody and the game
## stands still for ever (Godot 4.7, first visit with an empty shader cache). With the shaders ready first there is nothing to wait for.
## Kinds of materials of a scene: tools/football/keys.gd prints them.

const FILES: Array[String] = [
	"res://scripts/world/penguin_light.gdshader",
	"res://scripts/world/penguin_light_glass.gdshader",
	"res://assets/shaders/flutter.gdshader",
	"res://assets/shaders/water.gdshader",
	"res://assets/shaders/football_net.gdshader",
	"res://assets/shaders/football_fan.gdshader",
	"res://assets/shaders/football_aurora.gdshader",
	"res://assets/shaders/sea_water.gdshader",
	"res://assets/shaders/sea_wake.gdshader",
	"res://assets/shaders/sea_sky.gdshader",
	"res://assets/shaders/sea_window.gdshader",
	"res://assets/shaders/sea_sail.gdshader",
	"res://assets/shaders/sea_flag.gdshader",
	"res://assets/shaders/sea_rain.gdshader",
	"res://assets/shaders/sea_squall.gdshader",
	"res://assets/shaders/sea_arm.gdshader",
	"res://assets/shaders/sea_mark.gdshader",
	"res://assets/shaders/bow.gdshader",
	"res://assets/shaders/factory_belt.gdshader",
	"res://assets/shaders/flock.gdshader",
	"res://assets/shaders/hugs.gdshader",
	"res://assets/shaders/hugs_giant.gdshader",
	"res://assets/shaders/hugs_ground.gdshader",
	"res://assets/shaders/battle_mark.gdshader",
	"res://assets/shaders/site_ground.gdshader",
	"res://assets/shaders/site_water.gdshader",
	"res://assets/shaders/site_paint.gdshader",
	"res://assets/shaders/floe_glow.gdshader",
	"res://assets/shaders/floe_paint.gdshader",
	"res://assets/shaders/floe_snow.gdshader",
	"res://assets/shaders/slide_carpet.gdshader",
	"res://assets/shaders/slide.gdshader",
	"res://assets/shaders/lava.gdshader",
	"res://assets/shaders/slide_floor.gdshader",
	"res://assets/shaders/slide_sway.gdshader",
	"res://assets/shaders/slide_curtain.gdshader",
	"res://assets/shaders/slide_comet.gdshader",
	"res://assets/shaders/slide_gun.gdshader",
	"res://assets/shaders/slide_light.gdshader",
	"res://assets/shaders/city_paint.gdshader",
	"res://assets/shaders/hero_statue.gdshader",
	"res://assets/shaders/hero_ground.gdshader",
	"res://assets/shaders/hero_sea.gdshader",
	"res://assets/shaders/hero_sky.gdshader",
	"res://assets/shaders/hero_spin.gdshader",
	"res://assets/shaders/hero_wave.gdshader",
	"res://assets/shaders/hero_aura.gdshader",
]
## c = colours of points, s = these are sRGB, u = unshaded, e = emission, r = rim, a = alpha, d = alpha with depth, n = no shadows on it,
## t = texture, g = glowing texture added, f = without fog, + = light added, b = turned to the camera, w = grown along its normals, 1 and 2 = culling. Models come from the file without c and get it later.
const KINDS: Array[String] = ["", "c", "2", "2c", "2t", "t", "e", "ce", "2e", "2te", "u", "uc", "2u", "2uc", "2ucs", "ucs", "1u", "a", "ar", "au", "aut", "d", "dc", "dt", "2ucsan", "2ce", "2teg", "ct", "2d", "2cs", "auc", "ucf", "2ucf", "auc+f", "2auc+f", "de", "2ucsf", "2ucsaf", "2ucsa", "aer", "2ucsb", "auctsB", "autf+", "autf+B", "2uca", "2ucaB", "2ucaf+", "aucts", "1uw", "2ucaz", "teg", "2uazf", "2uaf", "dcs", "ae", "2aucsBt", "au+", "ut", "2aut"]
static var _kept: Array[Resource] = []


static func run() -> void:
	if not _kept.is_empty() or DisplayServer.get_name() == "headless":
		return
	var dot := PlaceholderTexture2D.new()
	for kind in KINDS:
		var look := StandardMaterial3D.new()
		look.vertex_color_use_as_albedo = "c" in kind
		look.vertex_color_is_srgb = "s" in kind
		look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if "u" in kind else BaseMaterial3D.SHADING_MODE_PER_PIXEL
		look.emission_enabled = "e" in kind
		look.rim_enabled = "r" in kind
		look.disable_receive_shadows = "n" in kind
		look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA if "a" in kind else BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS if "d" in kind else BaseMaterial3D.TRANSPARENCY_DISABLED
		look.cull_mode = BaseMaterial3D.CULL_DISABLED if "2" in kind else BaseMaterial3D.CULL_FRONT if "1" in kind else BaseMaterial3D.CULL_BACK
		look.disable_fog = "f" in kind
		look.no_depth_test = "z" in kind
		look.grow = "w" in kind
		if "b" in kind:
			look.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			look.billboard_keep_scale = true
		if "B" in kind:
			look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
			look.billboard_keep_scale = true
		if "+" in kind:
			look.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		if "t" in kind:
			look.albedo_texture = dot
		if "g" in kind:
			look.emission_texture = dot
			look.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		look.get_rid()
		_kept.append(look)
	var sky := ProceduralSkyMaterial.new()
	sky.use_debanding = false  # as in FootballStadium
	sky.get_rid()
	_kept.append(sky)
	for file in FILES:
		if ResourceLoader.exists(file):
			_kept.append(load(file))
