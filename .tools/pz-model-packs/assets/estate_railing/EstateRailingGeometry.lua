local function registerEstateRailingGeometry()
    local manager = TileGeometryManager.getInstance()
    local shapes = {}
    for tile = 32, 47 do
        local straight = tile % 4 < 2
        local owner = straight and "cjsEstate393DModels" or "Estate 39"
        local geometry = manager:getGeometry(owner, "robin_stair01", tile % 8, math.floor(tile / 8))
        if not geometry or geometry:isEmpty() then
            error("[cjsEstate393DModels] Missing railing geometry for robin_stair01_" .. tile)
        end
        shapes[tile] = geometry
    end
    for tile = 32, 47 do
        manager:copyGeometry("game", "robin_stair01", tile % 8, math.floor(tile / 8), shapes[tile])
    end
end

Events.OnLoadedTileDefinitions.Add(registerEstateRailingGeometry)
