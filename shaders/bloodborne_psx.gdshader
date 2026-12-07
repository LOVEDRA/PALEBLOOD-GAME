shader_type canvas_item;

uniform sampler2D screen_texture : hint_screen_texture, filter_nearest;
uniform vec2 target_resolution = vec2(480.0, 270.0);
uniform float color_levels : hint_range(4.0, 64.0) = 24.0;
uniform float dither_strength : hint_range(0.0, 1.0) = 0.35;

float bayer4x4(vec2 pos) {
    int x = int(mod(pos.x, 4.0));
    int y = int(mod(pos.y, 4.0));
    int index = y * 4 + x;
    float matrix[16] = float[16](
        0.0,  8.0,  2.0, 10.0,
        12.0, 4.0, 14.0,  6.0,
        3.0, 11.0,  1.0,  9.0,
        15.0, 7.0, 13.0,  5.0
    );
    return (matrix[index] / 16.0) - 0.5;
}

void fragment() {
    vec2 pixel_uv = floor(SCREEN_UV * target_resolution) / target_resolution;
    vec3 col = texture(screen_texture, pixel_uv).rgb;
    float dither = bayer4x4(floor(SCREEN_UV * target_resolution)) * (dither_strength / color_levels);
    col = floor((col + dither) * color_levels + 0.5) / color_levels;
    COLOR = vec4(clamp(col, 0.0, 1.0), 1.0);
}
