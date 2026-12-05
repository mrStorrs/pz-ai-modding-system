local function registerEstatePartitions()
    local manager = TileGeometryManager.getInstance()
    local indices = {22, 23, 56, 57, 58}
    local meshes = {}
    for i, index in ipairs(indices) do
        local mesh = manager:getGeometry("Estate 39", "robin_furniture02", index % 8, math.floor(index / 8))
        if not mesh or mesh:isEmpty() then
            error("[cjsEstate393DModels] Missing partition geometry for robin_furniture02_" .. index)
        end
        meshes[i] = mesh
    end
    for i, index in ipairs(indices) do
        manager:copyGeometry("game", "robin_furniture02", index % 8, math.floor(index / 8), meshes[i])
    end
end

Events.OnLoadedTileDefinitions.Add(registerEstatePartitions)
