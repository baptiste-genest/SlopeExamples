--- pull
-- main.cpp reads it with Snippet::get("pull"). atKeyframe is true only on that
-- frame, so the movement stops when the slide changes. secondsSinceKeyframe uses
-- the clock of the slide.
if t:beforeKeyframe("cost") then return 0.0 end
if t:atKeyframe("cost") then
    return 0.5 - 0.5 * math.cos(t.secondsSinceKeyframe("cost") * 1.1)
end
return 1.0

--- sweeps
-- main.cpp reads it too. To change the speed, edit it here and save, with no
-- new build.
if t:beforeKeyframe("alternate") then return 6 end
return math.min(10, math.floor(t.secondsSinceKeyframe("alternate") * 0.9))

--- turn
-- deck.yaml declares turn for star.frag, and slope takes its value from this
-- section.
return 0.5 - 0.5 * math.cos(t.secondsSinceKeyframe("local_step") * 1.2)

--- fit
-- the same for fit, which is 1 while local_step is the current keyframe
return t.duringKeyframe("local_step")
