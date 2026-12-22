-- The two sources. Each one returns a vec2. deck.yaml gives it to the uniform
-- with the same name, and also places a label on this point of the shader.

--- src_a
local a = t.from_begin * 2
return vec2(-0.55 + 0.18 * math.cos(a), 0.30 * math.sin(a))

--- src_b
local a = t.from_begin * 2 + math.pi
return vec2(0.55 + 0.18 * math.cos(a), 0.30 * math.sin(a))
