/**
 * RetainIQ AI - Dynamic Table, Pagination & Search Engine
 */

class RetainIQTable {
  constructor(options) {
    this.tableId = options.tableId;
    this.tbodyId = options.tbodyId;
    this.searchInputId = options.searchInputId;
    this.paginationId = options.paginationId;
    this.infoId = options.infoId;
    this.renderRow = options.renderRow;
    this.data = options.data || [];
    this.filteredData = [...this.data];
    this.currentPage = 1;
    this.pageSize = options.pageSize || 8;
    this.sortField = options.defaultSort || null;
    this.sortOrder = "desc";

    this.init();
  }

  init() {
    this.bindSearch();
    this.render();
  }

  bindSearch() {
    if (this.searchInputId) {
      const searchInput = document.getElementById(this.searchInputId);
      if (searchInput) {
        searchInput.addEventListener("input", (e) => {
          this.search(e.target.value);
        });
      }
    }
  }

  setData(newData) {
    this.data = newData;
    this.filteredData = [...newData];
    this.currentPage = 1;
    this.render();
  }

  search(query) {
    const q = query.toLowerCase().trim();
    if (!q) {
      this.filteredData = [...this.data];
    } else {
      this.filteredData = this.data.filter((item) => {
        return Object.values(item).some((val) => {
          if (val === null || val === undefined) return false;
          return String(val).toLowerCase().includes(q);
        });
      });
    }
    this.currentPage = 1;
    this.render();
  }

  filter(predicate) {
    this.filteredData = this.data.filter(predicate);
    this.currentPage = 1;
    this.render();
  }

  sortBy(field) {
    if (this.sortField === field) {
      this.sortOrder = this.sortOrder === "asc" ? "desc" : "asc";
    } else {
      this.sortField = field;
      this.sortOrder = "desc";
    }

    this.filteredData.sort((a, b) => {
      let valA = a[field];
      let valB = b[field];

      if (typeof valA === "string") valA = valA.toLowerCase();
      if (typeof valB === "string") valB = valB.toLowerCase();

      if (valA < valB) return this.sortOrder === "asc" ? -1 : 1;
      if (valA > valB) return this.sortOrder === "asc" ? 1 : -1;
      return 0;
    });

    this.render();
  }

  goToPage(page) {
    const totalPages = Math.ceil(this.filteredData.length / this.pageSize) || 1;
    if (page >= 1 && page <= totalPages) {
      this.currentPage = page;
      this.render();
    }
  }

  render() {
    const tbody = document.getElementById(this.tbodyId);
    if (!tbody) return;

    if (this.filteredData.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="12">
            <div class="empty-state">
              <div class="empty-state-icon"><i class="fas fa-search"></i></div>
              <div class="empty-state-title">No matching records found</div>
              <div class="empty-state-desc">Try adjusting your search criteria or resetting applied filters.</div>
            </div>
          </td>
        </tr>
      `;
      this.renderPagination(0, 0, 0);
      return;
    }

    const startIdx = (this.currentPage - 1) * this.pageSize;
    const endIdx = Math.min(startIdx + this.pageSize, this.filteredData.length);
    const pageData = this.filteredData.slice(startIdx, endIdx);

    tbody.innerHTML = pageData.map((item, idx) => this.renderRow(item, startIdx + idx)).join("");
    this.renderPagination(this.filteredData.length, startIdx + 1, endIdx);
  }

  renderPagination(totalItems, from, to) {
    if (this.infoId) {
      const infoEl = document.getElementById(this.infoId);
      if (infoEl) {
        if (totalItems === 0) {
          infoEl.innerText = "Showing 0 entries";
        } else {
          infoEl.innerText = `Showing ${from} to ${to} of ${totalItems} entries`;
        }
      }
    }

    if (this.paginationId) {
      const pagEl = document.getElementById(this.paginationId);
      if (!pagEl) return;

      const totalPages = Math.ceil(totalItems / this.pageSize) || 1;
      let html = `
        <button class="page-btn" ${this.currentPage === 1 ? "disabled" : ""} onclick="window['${this.tableId}'].goToPage(${this.currentPage - 1})">
          <i class="fas fa-chevron-left"></i>
        </button>
      `;

      for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= this.currentPage - 1 && i <= this.currentPage + 1)) {
          html += `
            <button class="page-btn ${this.currentPage === i ? "active" : ""}" onclick="window['${this.tableId}'].goToPage(${i})">
              ${i}
            </button>
          `;
        } else if (i === this.currentPage - 2 || i === this.currentPage + 2) {
          html += `<span style="padding:0 4px; color:var(--text-muted);">...</span>`;
        }
      }

      html += `
        <button class="page-btn" ${this.currentPage === totalPages ? "disabled" : ""} onclick="window['${this.tableId}'].goToPage(${this.currentPage + 1})">
          <i class="fas fa-chevron-right"></i>
        </button>
      `;

      pagEl.innerHTML = html;
    }
  }
}

window.RetainIQTable = RetainIQTable;
