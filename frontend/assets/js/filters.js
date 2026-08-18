/**
 * RetainIQ AI - Multi-Filter Synchronizer
 */

const RetainIQFilters = {
  bindFilters(tableInstance, filterConfigs = []) {
    filterConfigs.forEach(({ elementId, field }) => {
      const select = document.getElementById(elementId);
      if (select) {
        select.addEventListener("change", () => {
          this.applyFilters(tableInstance, filterConfigs);
        });
      }
    });
  },

  applyFilters(tableInstance, filterConfigs) {
    tableInstance.filter((item) => {
      return filterConfigs.every(({ elementId, field }) => {
        const select = document.getElementById(elementId);
        if (!select) return true;
        const selectedValue = select.value;
        if (!selectedValue || selectedValue === "ALL" || selectedValue === "All") return true;

        if (field === "assigned") {
          if (selectedValue === "ASSIGNED") return item.assignedAgent && item.assignedAgent !== "Unassigned";
          if (selectedValue === "UNASSIGNED") return !item.assignedAgent || item.assignedAgent === "Unassigned";
        }

        const itemVal = String(item[field] || "").toLowerCase();
        return itemVal === selectedValue.toLowerCase();
      });
    });
  }
};

window.RetainIQFilters = RetainIQFilters;
