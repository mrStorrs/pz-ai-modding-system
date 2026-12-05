local function registerEstateBathroomPartition()
    local manager = TileGeometryManager.getInstance()
    local west = manager:getGeometry("Estate 39", "robin_furniture02", 6, 2)
    local north = manager:getGeometry("Estate 39", "robin_furniture02", 7, 2)
    if not west or west:isEmpty() or not north or north:isEmpty() then
        error("[cjsEstate393DModels] Missing bathroom partition geometry")
    end
    manager:copyGeometry("game", "robin_furniture02", 6, 2, west)
    manager:copyGeometry("game", "robin_furniture02", 7, 2, north)
end

Events.OnLoadedTileDefinitions.Add(registerEstateBathroomPartition)
