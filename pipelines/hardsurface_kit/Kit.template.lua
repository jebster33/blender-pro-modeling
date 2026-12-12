--!strict
-- Import @PRE@_Kit.glb once with "Import Only As Model" on, keep it in ReplicatedStorage, then:
--   local Gun = require(path.@PRE@Kit)
--   local gun = Gun.new(ReplicatedStorage.@PRE@_Kit)           -- @BARE@
--   Gun.attach(gun, kit, "@ATT@"); Gun.detach(gun, "@ATT@")
--   Gun.pose(gun, "@POSE@", 1)                        -- 0 = rest, 1 = full travel
-- All positions are read from the imported kit, so import scale does not matter.@NOTE@
local Gun = {}

local ROOT, PREFIX = "@ROOT@", "@PREFIX@"
local DEFAULT = { @DEFAULT@ }

-- attaching a part brings its host, removing the host removes the part
local HOST: { [string]: string } = { @HOSTS@ }
-- welded to this part instead of the frame, so they move with it
local RIDES: { [string]: string } = { @RIDES@ }
-- pieces that always travel with a part
local EXTRA: { [string]: { string } } = {
@EXTRA@
}
-- hinge / slide are fractions of the part's Size, turn is degrees. Parts with both turn from 0 to 1, then slide from 1 to 2.
local MOVES: { [string]: any } = {
@MOVES@
}

local function find(model: Instance, name: string): BasePart?
	return model:FindFirstChild(name, true) :: BasePart?
end

local function add(gun: Model, kit: Instance, name: string)
	if find(gun, name) then return end
	local hostName = RIDES[name] or ROOT
	if hostName ~= ROOT then add(gun, kit, hostName) end
	local src, kitHost, host = find(kit, name), find(kit, hostName), find(gun, hostName)
	assert(src and kitHost and host, "@PRE@Kit: missing part " .. name)
	local part = src:Clone()
	part.Anchored, part.CanCollide, part.Massless = false, false, true
	if name:find("_Glass", 1, true) then
		-- SmoothPlastic, not Glass: Roblox hides other transparent things (the second lens) behind Glass
		part.Material, part.Transparency, part.CastShadow = Enum.Material.SmoothPlastic, 0.93, false
	elseif name:find("_Reticle", 1, true) or name:find("_Glow", 1, true) then
		part.Material, part.Color, part.CastShadow = Enum.Material.Neon, Color3.new(1, 0, 0), false
	elseif name:find("_Crosshair", 1, true) then
		part.Material, part.Color, part.CastShadow = Enum.Material.SmoothPlastic, Color3.new(0, 0, 0), false
	end
	local weld = Instance.new("Weld")
	weld.Name, weld.Part0, weld.Part1 = "Mount", host, part
	weld.C0 = kitHost.CFrame:ToObjectSpace(src.CFrame)
	weld:SetAttribute("Rest", weld.C0)
	part.CFrame = host.CFrame * weld.C0
	weld.Parent = part
	part.Parent = gun
end

function Gun.attach(gun: Model, kit: Instance, name: string)
	if name:sub(1, 7) == "Muzzle_" then -- one muzzle device at a time
		for _, p in gun:GetChildren() do
			if p.Name:sub(1, 7) == "Muzzle_" and p.Name ~= name then p:Destroy() end
		end
	end
	if HOST[name] then Gun.attach(gun, kit, HOST[name]) end
	add(gun, kit, name)
	for _, extra in EXTRA[name] or {} do add(gun, kit, extra) end
end

function Gun.detach(gun: Model, name: string)
	for child, host in HOST do
		if host == name then Gun.detach(gun, child) end
	end
	for child, host in RIDES do
		if host == name then Gun.detach(gun, child) end
	end
	for _, extra in EXTRA[name] or {} do
		local p = find(gun, extra)
		if p then p:Destroy() end
	end
	local part = find(gun, name)
	if part then part:Destroy() end
end

-- Moves one part between rest (0) and full travel. Call it from a tween or RunService to animate.
function Gun.pose(gun: Model, name: string, alpha: number)
	local part, move = find(gun, name), MOVES[name]
	if not part or not move then return end
	local weld = part:FindFirstChild("Mount") :: Weld
	local c0 = weld:GetAttribute("Rest") :: CFrame
	local turn, slide = alpha, alpha
	if move.turn and move.slide then turn, slide = math.min(alpha, 1), math.max(alpha - 1, 0) end
	-- travel is along the part's rest axes, so it goes before the turn
	if move.slide then c0 *= CFrame.new(move.slide * part.Size * slide) end
	if move.turn then
		local pivot, t = CFrame.new(move.hinge * part.Size), move.turn * math.rad(turn)
		c0 *= pivot * CFrame.Angles(t.X, t.Y, t.Z) * pivot:Inverse()
	end
	weld.C0 = c0
end

function Gun.new(kit: Instance): Model
	local gun = Instance.new("Model")
	gun.Name = "@NAME@"
	local src = find(kit, ROOT)
	assert(src, "@PRE@Kit: kit has no " .. ROOT)
	local root = src:Clone()
	root.Anchored, root.CanCollide = false, false
	root.Parent = gun
	gun.PrimaryPart = root
	for _, p in kit:GetDescendants() do
		if p:IsA("BasePart") and p.Name:sub(1, #PREFIX) == PREFIX and p.Name ~= ROOT then add(gun, kit, p.Name) end
	end
	for _, name in DEFAULT do Gun.attach(gun, kit, name) end
	return gun
end

return Gun
