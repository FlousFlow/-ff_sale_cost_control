/** @odoo-module **/
// Pure browser-side check. The server remains authoritative.
export function evaluateGroups(groups, reduction, round) {
    if (!Number.isFinite(reduction) || reduction < 0 || (!groups.length && reduction)) {
        throw new Error("Invalid reduction");
    }
    const base = groups.reduce((sum, row) => sum + Math.max(row.revenue, 0), 0);
    const result = [];
    for (const row of groups) {
        if (![row.revenue, row.cost, row.quantity].every(Number.isFinite) || row.quantity <= 0) {
            throw new Error("Invalid cost-control inputs");
        }
        const net = row.revenue - (base ? reduction * Math.max(row.revenue, 0) / base : 0);
        if (round(net) < round(row.cost)) {
            result.push({ ...row, netUnit: net / row.quantity, minimumUnit: row.cost / row.quantity });
        }
    }
    return result;
}

export function packagedUnitCost(unitCost, packagingQty = 1) {
    if (!Number.isFinite(unitCost) || unitCost < 0 || !Number.isFinite(packagingQty) || packagingQty <= 0) {
        throw new Error("Invalid packaged cost inputs");
    }
    return unitCost * packagingQty;
}
