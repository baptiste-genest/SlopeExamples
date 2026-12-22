-- The shape of the animation, reloaded when you save this file. The grid, the
-- loop and the upload are in main.cpp. A "--- name" line starts a section.

--- speed
-- param() declares a value that you can change. It is in the same Tuner panel as
-- the value declared in main.cpp.
return param("ripple/speed", 1.6, 0.0, 5.0)

--- wave
-- Called once for each vertex, with the squared distance to the center.
-- t.from_begin is the time since the start of the talk, in seconds.
return function(r2)
    return math.sin(8 * r2 - t.from_begin * speed) * math.exp(-1.5 * r2)
end
