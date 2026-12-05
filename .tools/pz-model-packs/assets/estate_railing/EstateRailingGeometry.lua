local function registerEstateRailingGeometry()
    local manager = TileGeometryManager.getInstance()
    local shapes = {}
    local indices = {16, 17, 18, 19, 24, 25, 26, 27, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 56, 57, 58, 59}
    for _, tile in ipairs(indices) do
        local straight = tile < 32 or tile >= 48 or tile % 4 < 2
        local owner = straight and "cjsEstate393DModels" or "Estate 39"
        local geometry = manager:getGeometry(owner, "robin_stair01", tile % 8, math.floor(tile / 8))
        if not geometry or geometry:isEmpty() then
            error("[cjsEstate393DModels] Missing railing geometry for robin_stair01_" .. tile)
        end
        shapes[tile] = geometry
    end
    for _, tile in ipairs(indices) do
        manager:copyGeometry("game", "robin_stair01", tile % 8, math.floor(tile / 8), shapes[tile])
    end
end

Events.OnLoadedTileDefinitions.Add(registerEstateRailingGeometry)
