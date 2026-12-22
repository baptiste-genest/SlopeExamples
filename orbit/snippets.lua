-- A "--- name" line starts a section. A section that returns a number or a
-- vector gives a value. A section that returns a function gives a function that
-- deck.yaml can sample. Each section can use `t` and the other names in this
-- file. Slope reads the file again when you save it.

--- R
-- param() declares a value that you can change in the Tuner (key A), and Ctrl+S
-- saves it. The sections below use it by name.
return param("orbit/radius", 1.15, 0.7, 2.0)

--- tilt
-- sinceKeyframe goes from 0 to 1 during the transition to the frame with
-- `keyframe: tilted`, then stays at 1. duringKeyframe lasts one slide only.
return 0.6 * t:sinceKeyframe("tilted")

--- moon
-- It has three components, so deck.yaml uses it as a point of the 3D scene, for
-- the `point:` object and for the label that follows it.
local a = t.from_begin * param("orbit/speed", 0.6, 0.0, 3.0)
return vec3(R * math.cos(a),
            R * math.sin(a) * math.cos(tilt),
            R * math.sin(a) * math.sin(tilt))

--- ring
-- A `curve:` item samples this function on [0, 1]. The function itself converts
-- [0, 1] to an angle, so the item does not need a `u:` key.
return function(s)
    local a = s * 2 * math.pi
    return vec3(R * math.cos(a),
                R * math.sin(a) * math.cos(tilt),
                R * math.sin(a) * math.sin(tilt))
end

--- planet
-- The same for a `surface:` item, on the unit square. Its argument is a vec2.
return function(uv)
    local r = 0.55
    local theta, phi = uv.x * 2 * math.pi, uv.y * math.pi
    return vec3(r * math.sin(phi) * math.cos(theta),
                r * math.sin(phi) * math.sin(theta),
                r * math.cos(phi))
end
