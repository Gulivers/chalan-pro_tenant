<template>
  <JRPage>
    <JRPageHeader :title="$t('workOrderStatusMonitor.title')" />

    <Message class="jr-wip__info" severity="info" :closable="false">
      {{ $t("workOrderStatusMonitor.sortHint") }}
    </Message>

    <JRToolbar>
      <template #start>
        <div class="jr-wip__search">
          <label class="jr-sr-only" for="wip-search-input">
            {{ $t("workOrderStatusMonitor.searchLabel") }}
          </label>
          <JRInput
            inputId="wip-search-input"
            v-model="search"
            type="search"
            :placeholder="$t('workOrderStatusMonitor.searchPlaceholder')"
            autocomplete="off"
            :spellcheck="false"
            enterkeyhint="search"
            @keydown.enter.prevent="applyImmediateSearch" />
        </div>
      </template>

      <template #stats>
        <div class="jr-wip__stats" aria-live="polite">
          <JRBadge
            :value="
              $t('workOrderStatusMonitor.badgeAccounts', {
                count: stats.open_accounts,
              })
            "
            severity="secondary" />
          <JRBadge
            :value="
              $t('workOrderStatusMonitor.badgeOpenOrders', {
                count: stats.open_orders,
              })
            "
            :severity="stats.open_orders > 0 ? 'info' : 'secondary'" />
          <JRBadge
            v-if="!isMobile"
            :value="
              $t('workOrderStatusMonitor.badgeCompletedOrders', {
                count: stats.terminal_orders,
              })
            "
            :severity="stats.terminal_orders > 0 ? 'success' : 'secondary'" />
        </div>
      </template>

      <template #actions>
        <JRSelect
          v-if="!isMobile"
          class="jr-wip__entries"
          inputId="wip-per-page"
          :ariaLabel="$t('common.entriesPerPage')"
          v-model="perPage"
          :options="pageOptions"
          optionLabel="label"
          optionValue="value" />
        <JRButton
          type="button"
          variant="ghost"
          size="sm"
          :disabled="loading"
          @click="refresh">
          {{ $t("common.refresh") }}
        </JRButton>
      </template>
    </JRToolbar>

    <div
      class="jr-wip__filters"
      role="group"
      :aria-label="$t('workOrderStatusMonitor.title')">
      <JRField
        :label="$t('workOrderStatusMonitor.filterByStatus')"
        inputId="wip-status-select">
        <JRSelect
          inputId="wip-status-select"
          v-model="statusFilter"
          :options="statusOptions"
          optionLabel="label"
          optionValue="value"
          filter
          showClear
          :placeholder="$t('workOrderStatusMonitor.allStatuses')" />
      </JRField>

      <JRField
        :label="$t('workOrderStatusMonitor.filterByCategory')"
        inputId="wip-category-select">
        <JRSelect
          inputId="wip-category-select"
          v-model="categoryFilter"
          :options="categoryOptions"
          optionLabel="label"
          optionValue="value"
          filter
          showClear
          :placeholder="$t('workOrderStatusMonitor.allCategories')" />
      </JRField>

      <div class="jr-wip__completed">
        <JRCheckbox
          inputId="wip-include-terminal"
          v-model="includeTerminal"
          :label="$t('workOrderStatusMonitor.includeCompleted')" />
      </div>

      <div class="jr-wip__filter-actions">
        <JRButton
          type="button"
          variant="secondary"
          size="sm"
          :disabled="!hasFilters || loading"
          @click="clearFilters">
          {{ $t("workOrderStatusMonitor.clearFilters") }}
        </JRButton>
        <JRButton
          type="button"
          variant="secondary"
          size="sm"
          :disabled="exporting || loading"
          :aria-busy="exporting ? 'true' : 'false'"
          @click="downloadExcel">
          <img
            src="@/assets/img/microsoft-excel-icon.svg"
            alt=""
            width="16"
            height="16"
            class="jr-wip__excel-icon" />
          {{ $t("workOrderStatusMonitor.downloadExcel") }}
        </JRButton>
      </div>
    </div>

    <!-- Phone scan list -->
    <div
      v-if="isMobile"
      class="jr-wip__mobile"
      :aria-busy="loading ? 'true' : 'false'">
      <p v-if="loading && !groups.length" class="jr-wip__loading" role="status">
        {{ $t("workOrderStatusMonitor.loading") }}
      </p>

      <JREmptyState
        v-else-if="!groups.length"
        :title="emptyTitle"
        :description="emptyDescription">
        <JRButton
          v-if="loadError"
          type="button"
          variant="ghost"
          size="sm"
          @click="refresh">
          {{ $t("common.refresh") }}
        </JRButton>
        <JRButton
          v-else-if="hasFilters"
          type="button"
          variant="ghost"
          size="sm"
          @click="clearFilters">
          {{ $t("workOrderStatusMonitor.clearFilters") }}
        </JRButton>
      </JREmptyState>

      <div v-else class="jr-wip__mobile-groups">
        <section
          v-for="group in groups"
          :key="group.work_account_id"
          class="jr-wip__mobile-group">
          <header class="jr-wip__mobile-group-head">
            <div class="jr-wip__group-title-wrap">
              <router-link
                class="jr-wip__account-link"
                :to="accountViewerTo(group.work_account_id)">
                {{ group.title }}
              </router-link>
              <span class="jr-wip__wa-id">(WA #{{ group.work_account_id }})</span>
              <p v-if="accountMetaLine(group)" class="jr-wip__account-meta">
                {{ accountMetaLine(group) }}
              </p>
            </div>
            <div class="jr-wip__group-badges">
              <JRBadge
                v-if="group.open_count > 0"
                :value="
                  $t('workOrderStatusMonitor.groupOpenBadge', {
                    count: group.open_count,
                  })
                "
                severity="info" />
              <JRBadge
                v-if="group.terminal_count > 0"
                :value="
                  $t('workOrderStatusMonitor.groupCompletedBadge', {
                    count: group.terminal_count,
                  })
                "
                severity="success" />
            </div>
          </header>

          <ul class="jr-wip__rows">
            <li
              v-for="wo in group.work_orders"
              :key="wo.id"
              class="jr-wip__row"
              :class="{ 'jr-wip__row--terminal': wo.is_terminal }">
              <div class="jr-wip__row-main">
                <div class="jr-wip__row-top">
                  <router-link
                    class="jr-wip__order-link"
                    :to="orderViewerTo(group.work_account_id, wo.id)">
                    #{{ wo.id }}
                  </router-link>
                  <JRBadge
                    :value="formatCategory(wo.category_name)"
                    severity="info" />
                </div>
                <p class="jr-wip__meta">
                  <span class="jr-wip__num">{{ formatDate(wo.date) }}</span>
                  <span
                    v-if="!wo.is_terminal && wo.days_open != null"
                    class="jr-wip__age"
                    :class="ageClass(wo.days_open)">
                    ·
                    {{
                      $t("workOrderStatusMonitor.daysShort", {
                        days: wo.days_open,
                      })
                    }}
                  </span>
                  <span v-if="wo.crew_title"> · {{ wo.crew_title }}</span>
                </p>
              </div>
              <div class="jr-wip__row-aside">
                <JRBadge
                  :value="statusLabel(wo)"
                  :severity="statusSeverity(wo)" />
              </div>
            </li>
          </ul>
        </section>
      </div>

      <Paginator
        v-if="totalAccounts > 0"
        class="jr-wip__pager"
        :rows="perPage"
        :totalRecords="totalAccounts"
        :first="tableFirst"
        template="PrevPageLink CurrentPageReport NextPageLink"
        currentPageReportTemplate="{first}–{last} of {totalRecords}"
        @page="onPage" />
    </div>

    <!-- Desktop / tablet grouped table (exact Django Admin WIP layout in JR style) -->
    <div
      v-else
      class="jr-wip__panel"
      :aria-busy="loading ? 'true' : 'false'">
      <p v-if="loading && !groups.length" class="jr-wip__loading" role="status">
        {{ $t("workOrderStatusMonitor.loading") }}
      </p>

      <JREmptyState
        v-else-if="!groups.length"
        :title="emptyTitle"
        :description="emptyDescription">
        <JRButton
          v-if="loadError"
          type="button"
          variant="ghost"
          size="sm"
          @click="refresh">
          {{ $t("common.refresh") }}
        </JRButton>
        <JRButton
          v-else-if="hasFilters"
          type="button"
          variant="ghost"
          size="sm"
          @click="clearFilters">
          {{ $t("workOrderStatusMonitor.clearFilters") }}
        </JRButton>
      </JREmptyState>

      <div v-else class="jr-wip__table-wrap">
        <table class="jr-wip__table">
          <thead>
            <tr>
              <th scope="col" class="jr-wip__col-status">
                {{ $t("workOrderStatusMonitor.colStatus") }}
              </th>
              <th scope="col" class="jr-wip__col-order">
                {{ $t("workOrderStatusMonitor.colOrder") }}
              </th>
              <th scope="col" class="jr-wip__col-category">
                {{ $t("workOrderStatusMonitor.colCategory") }}
              </th>
              <th scope="col" class="jr-wip__col-crew">
                {{ $t("workOrderStatusMonitor.colCrew") }}
              </th>
              <th scope="col" class="jr-wip__col-date">
                {{ $t("workOrderStatusMonitor.colDate") }}
              </th>
              <th scope="col" class="jr-wip__col-age">
                {{ $t("workOrderStatusMonitor.colAge") }}
              </th>
              <th scope="col" class="jr-wip__col-updated">
                {{ $t("workOrderStatusMonitor.colUpdated") }}
              </th>
            </tr>
          </thead>
          <tbody>
            <template
              v-for="group in groups"
              :key="group.work_account_id">
              <tr class="jr-wip__group-row">
                <td colspan="7">
                  <div class="jr-wip__group-header">
                    <div class="jr-wip__group-left">
                      <router-link
                        class="jr-wip__account-link"
                        :to="accountViewerTo(group.work_account_id)">
                        {{ group.title }}
                      </router-link>
                      <span class="jr-wip__wa-id">
                        (WA #{{ group.work_account_id }})
                      </span>
                      <span
                        v-if="accountMetaLine(group)"
                        class="jr-wip__account-meta-inline">
                        · {{ accountMetaLine(group) }}
                      </span>
                    </div>
                    <div class="jr-wip__group-right">
                      <span
                        v-if="group.oldest_open_date"
                        class="jr-wip__oldest">
                        {{ $t("workOrderStatusMonitor.oldestOpen") }}:
                        <strong class="jr-wip__num">
                          {{ formatDate(group.oldest_open_date) }}
                        </strong>
                      </span>
                      <span class="jr-wip__group-sep" aria-hidden="true">|</span>
                      <span class="jr-wip__group-count">
                        {{ $t("workOrderStatusMonitor.groupOpenLabel") }}:
                        <strong>{{ group.open_count }}</strong>
                      </span>
                      <span
                        v-if="group.terminal_count > 0"
                        class="jr-wip__group-count">
                        · {{ $t("workOrderStatusMonitor.groupCompletedLabel") }}:
                        <strong>{{ group.terminal_count }}</strong>
                      </span>
                    </div>
                  </div>
                </td>
              </tr>

              <tr
                v-for="wo in group.work_orders"
                :key="wo.id"
                class="jr-wip__data-row"
                :class="{ 'jr-wip__row--terminal': wo.is_terminal }">
                <td class="jr-wip__col-status">
                  <JRBadge
                    :value="statusLabel(wo)"
                    :severity="statusSeverity(wo)" />
                </td>
                <td class="jr-wip__col-order">
                  <router-link
                    class="jr-wip__order-link"
                    :to="orderViewerTo(group.work_account_id, wo.id)">
                    #{{ wo.id }}
                  </router-link>
                </td>
                <td class="jr-wip__col-category">
                  <JRBadge
                    :value="formatCategory(wo.category_name)"
                    severity="info" />
                </td>
                <td class="jr-wip__col-crew">
                  {{ wo.crew_title || "—" }}
                </td>
                <td class="jr-wip__col-date jr-wip__num">
                  {{ formatDate(wo.date) }}
                </td>
                <td class="jr-wip__col-age jr-wip__num">
                  <span
                    v-if="!wo.is_terminal && wo.days_open != null"
                    class="jr-wip__age"
                    :class="ageClass(wo.days_open)">
                    {{
                      $t("workOrderStatusMonitor.daysShort", {
                        days: wo.days_open,
                      })
                    }}
                  </span>
                  <span v-else class="jr-wip__muted">—</span>
                </td>
                <td class="jr-wip__col-updated jr-wip__num jr-wip__muted">
                  {{ formatDate(wo.status_updated_at) }}
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>

      <Paginator
        v-if="totalAccounts > 0"
        class="jr-wip__pager"
        :rows="perPage"
        :totalRecords="totalAccounts"
        :first="tableFirst"
        template="FirstPageLink PrevPageLink PageLinks NextPageLink LastPageLink CurrentPageReport"
        currentPageReportTemplate="{first}–{last} of {totalRecords}"
        @page="onPage" />
    </div>
  </JRPage>
</template>

<script>
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import axios from "axios";
import dayjs from "dayjs";
import Message from "primevue/message";
import Paginator from "primevue/paginator";
import {
  JRPage,
  JRPageHeader,
  JRToolbar,
  JRButton,
  JRSelect,
  JRInput,
  JRField,
  JRCheckbox,
  JRBadge,
  JREmptyState,
} from "@ui";
import { workOrderStatusSeverity } from "@/utils/workOrderStatus";
import { tStatus } from "@/utils/statusI18n";

const ENDPOINT = "/api/work-order-status-monitor/";
const EXPORT_ENDPOINT = "/api/work-order-status-monitor/excel/";
const PHONE_MQ = "(max-width: 767.98px)";
const EMOJI_RE =
  /[\p{Emoji_Presentation}\p{Extended_Pictographic}\uFE0F\u200D]/gu;

function stripEmoji(text) {
  return String(text || "").replace(EMOJI_RE, "").replace(/\s+/g, " ").trim();
}

export default {
  name: "WorkOrderStatusMonitorView",
  components: {
    Message,
    Paginator,
    JRPage,
    JRPageHeader,
    JRToolbar,
    JRButton,
    JRSelect,
    JRInput,
    JRField,
    JRCheckbox,
    JRBadge,
    JREmptyState,
  },
  setup() {
    const { t } = useI18n();

    const groups = ref([]);
    const stats = ref({
      open_accounts: 0,
      open_orders: 0,
      terminal_orders: 0,
    });
    const loading = ref(true);
    const exporting = ref(false);
    const loadError = ref(false);
    const currentPage = ref(1);
    const perPage = ref(25);
    const totalAccounts = ref(0);

    const search = ref("");
    const statusFilter = ref(null);
    const categoryFilter = ref(null);
    const includeTerminal = ref(false);

    const availableStatuses = ref([]);
    const availableCategories = ref([]);
    const isMobile = ref(false);
    let searchTimer = null;
    let mq = null;

    const pageOptions = [
      { label: "25", value: 25 },
      { label: "50", value: 50 },
      { label: "100", value: 100 },
    ];

    const tableFirst = computed(() => (currentPage.value - 1) * perPage.value);

    const hasFilters = computed(
      () =>
        !!(
          search.value.trim() ||
          statusFilter.value ||
          categoryFilter.value ||
          includeTerminal.value
        )
    );

    const statusOptions = computed(() =>
      availableStatuses.value.map((st) => ({
        value: st.code,
        label: tStatus(st.code, st.name),
      }))
    );

    const categoryOptions = computed(() =>
      availableCategories.value.map((cat) => ({
        value: cat.id,
        label: stripEmoji(cat.name).toUpperCase() || cat.name,
      }))
    );

    const accountMetaLine = (group) => {
      const parts = [];
      if (group.builder_name) parts.push(group.builder_name);
      if (group.community_name) parts.push(group.community_name);
      if (group.lot) parts.push(t("workAccounts.lotValue", { lot: group.lot }));
      if (group.house_model_name) parts.push(group.house_model_name);
      return parts.join(" · ");
    };

    const emptyTitle = computed(() => {
      if (loadError.value) return t("workOrderStatusMonitor.loadErrorTitle");
      if (hasFilters.value) return t("workOrderStatusMonitor.emptyFilteredTitle");
      return t("workOrderStatusMonitor.emptyTitle");
    });

    const emptyDescription = computed(() => {
      if (loadError.value) return t("workOrderStatusMonitor.loadErrorDesc");
      if (hasFilters.value) return t("workOrderStatusMonitor.emptyFilteredDesc");
      return t("workOrderStatusMonitor.emptyDesc");
    });

    const syncViewport = () => {
      if (typeof window === "undefined") return;
      isMobile.value = window.matchMedia(PHONE_MQ).matches;
    };

    const loadMonitor = async () => {
      loading.value = true;
      loadError.value = false;
      try {
        const params = {
          page: currentPage.value,
          per_page: perPage.value,
          include_terminal: includeTerminal.value ? "1" : "0",
        };
        if (search.value.trim()) params.search = search.value.trim();
        if (statusFilter.value) params.status = statusFilter.value;
        if (categoryFilter.value) params.category = categoryFilter.value;

        const { data } = await axios.get(ENDPOINT, { params });
        groups.value = Array.isArray(data?.items) ? data.items : [];
        totalAccounts.value = Number(data?.totalAccounts || 0);
        if (data?.stats) {
          stats.value = {
            open_accounts: Number(data.stats.open_accounts || 0),
            open_orders: Number(data.stats.open_orders || 0),
            terminal_orders: Number(data.stats.terminal_orders || 0),
          };
        }
        if (Array.isArray(data?.filters?.statuses)) {
          availableStatuses.value = data.filters.statuses;
        }
        if (Array.isArray(data?.filters?.categories)) {
          availableCategories.value = data.filters.categories;
        }
      } catch (err) {
        console.error("Error loading work order status monitor:", err);
        loadError.value = true;
        groups.value = [];
        totalAccounts.value = 0;
      } finally {
        loading.value = false;
      }
    };

    const refresh = () => {
      loadMonitor();
    };

    const downloadExcel = async () => {
      if (exporting.value) return;
      exporting.value = true;
      try {
        const params = {
          include_terminal: includeTerminal.value ? "1" : "0",
        };
        if (search.value.trim()) params.search = search.value.trim();
        if (statusFilter.value) params.status = statusFilter.value;
        if (categoryFilter.value) params.category = categoryFilter.value;

        const resp = await axios.get(EXPORT_ENDPOINT, {
          params,
          responseType: "blob",
        });
        const blob = new Blob([resp.data], {
          type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = `work_in_progress_${dayjs().format("YYYYMMDD")}.xlsx`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
      } catch (err) {
        console.error("Error exporting work in progress Excel:", err);
      } finally {
        exporting.value = false;
      }
    };

    const applyImmediateSearch = () => {
      if (searchTimer) {
        clearTimeout(searchTimer);
        searchTimer = null;
      }
      currentPage.value = 1;
      loadMonitor();
    };

    const clearFilters = () => {
      search.value = "";
      statusFilter.value = null;
      categoryFilter.value = null;
      includeTerminal.value = false;
      currentPage.value = 1;
    };

    const onPage = (event) => {
      currentPage.value = (event.page ?? 0) + 1;
      if (event.rows && event.rows !== perPage.value) {
        perPage.value = event.rows;
        currentPage.value = 1;
        return;
      }
      loadMonitor();
    };

    const formatDate = (value) => {
      if (!value) return "—";
      const d = dayjs(value);
      return d.isValid() ? d.format("MM/DD/YYYY") : String(value);
    };

    const formatCategory = (name) => {
      const cleaned = stripEmoji(name);
      return (cleaned || t("workOrderViewer.generalCategory")).toUpperCase();
    };

    const statusLabel = (wo) => tStatus(wo.status_code, wo.status_name);
    const statusSeverity = (wo) =>
      workOrderStatusSeverity({
        status_code: wo.status_code,
        is_terminal: !!wo.is_terminal,
      });

    const ageClass = (days) => ({
      "jr-wip__age--warn": days >= 14 && days < 30,
      "jr-wip__age--danger": days >= 30,
    });

    const accountViewerTo = (workAccountId) => ({
      name: "work-order-viewer",
      params: { id: workAccountId },
    });

    const orderViewerTo = (workAccountId, eventId) => ({
      name: "work-order-viewer",
      params: { id: workAccountId },
      query: { order: String(eventId), tab: "status" },
    });

    watch([statusFilter, categoryFilter, includeTerminal, perPage], () => {
      currentPage.value = 1;
      loadMonitor();
    });

    watch(search, () => {
      if (searchTimer) clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        currentPage.value = 1;
        loadMonitor();
      }, 300);
    });

    onMounted(() => {
      syncViewport();
      mq = window.matchMedia?.(PHONE_MQ);
      mq?.addEventListener?.("change", syncViewport);
      loadMonitor();
    });

    onUnmounted(() => {
      if (searchTimer) clearTimeout(searchTimer);
      mq?.removeEventListener?.("change", syncViewport);
    });

    return {
      groups,
      stats,
      loading,
      exporting,
      loadError,
      currentPage,
      perPage,
      totalAccounts,
      search,
      statusFilter,
      categoryFilter,
      includeTerminal,
      statusOptions,
      categoryOptions,
      pageOptions,
      isMobile,
      tableFirst,
      hasFilters,
      emptyTitle,
      emptyDescription,
      refresh,
      downloadExcel,
      applyImmediateSearch,
      clearFilters,
      onPage,
      formatDate,
      formatCategory,
      statusLabel,
      statusSeverity,
      ageClass,
      accountMetaLine,
      accountViewerTo,
      orderViewerTo,
    };
  },
};
</script>

<style scoped>
.jr-wip__info {
  margin: 0 0 0.75rem;
}

/* Keep toolbar + filter strip inside the page width (matches /stock-urgency). */
:deep(.jr-toolbar) {
  min-width: 0;
  max-width: 100%;
}

:deep(.jr-toolbar__start),
:deep(.jr-toolbar__stats),
:deep(.jr-toolbar__actions) {
  min-width: 0;
}

:deep(.jr-toolbar__actions) {
  flex-wrap: wrap;
  justify-content: flex-end;
}

.jr-wip__search {
  width: 100%;
  min-width: 0;
  max-width: 22rem;
}

.jr-wip__stats {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  max-width: 100%;
}

.jr-wip__entries {
  width: 5.5rem;
  min-width: 5.5rem;
  max-width: 5.5rem;
  flex: 0 0 auto;
}

.jr-wip__filters {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(11rem, 1fr));
  gap: 0.75rem 1rem;
  margin: 0.75rem 0 1rem;
  align-items: end;
  padding: 0.75rem;
  background: var(--color-jr-surface);
  border: 1px solid var(--color-jr-border);
  border-radius: 0;
  box-sizing: border-box;
  max-width: 100%;
  min-width: 0;
}

.jr-wip__completed {
  display: flex;
  align-items: center;
  min-height: 2.35rem;
  align-self: end;
}

.jr-wip__filter-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  justify-content: flex-start;
  gap: 0.5rem;
  min-width: 0;
}

.jr-wip__excel-icon {
  display: inline-block;
  vertical-align: -0.15em;
  margin-right: 0.35rem;
}

.jr-wip__panel {
  border: 1px solid var(--color-jr-border);
  border-radius: var(--radius-jr-panel);
  background: var(--color-jr-surface);
  overflow: hidden;
}

.jr-wip__loading {
  margin: 0;
  padding: 1.25rem 1rem;
  font-size: 0.875rem;
  color: var(--color-jr-muted);
}

.jr-wip__table-wrap {
  width: 100%;
  overflow-x: auto;
}

.jr-wip__table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.jr-wip__table thead th {
  padding: 0.6rem 0.75rem;
  text-align: left;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--color-jr-muted);
  background: var(--color-jr-surface-muted);
  border-bottom: 1px solid var(--color-jr-border);
  white-space: nowrap;
}

.jr-wip__table thead th.jr-wip__col-age {
  text-align: right;
}

.jr-wip__group-row td {
  padding: 0.55rem 0.75rem;
  background: var(--color-jr-surface-muted);
  border-top: 2px solid var(--color-jr-border);
  border-bottom: 1px solid var(--color-jr-border);
}

.jr-wip__table tbody .jr-wip__group-row:first-child td {
  border-top: none;
}

.jr-wip__group-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem 1rem;
}

.jr-wip__group-left {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.25rem 0.4rem;
  min-width: 0;
}

.jr-wip__group-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.75rem;
  color: var(--color-jr-muted);
}

.jr-wip__group-right strong {
  color: var(--color-jr-text);
  font-weight: 600;
}

.jr-wip__group-sep {
  color: var(--color-jr-hover-border);
}

.jr-wip__account-link {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-jr-primary);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.jr-wip__account-link:hover {
  text-decoration: underline;
}

.jr-wip__wa-id {
  font-size: 0.75rem;
  color: var(--color-jr-muted);
  font-variant-numeric: tabular-nums;
}

.jr-wip__account-meta-inline {
  font-size: 0.75rem;
  color: var(--color-jr-muted);
}

.jr-wip__account-meta {
  margin: 0.15rem 0 0;
  font-size: 0.75rem;
  color: var(--color-jr-muted);
  line-height: 1.35;
}

.jr-wip__data-row td {
  padding: 0.55rem 0.75rem;
  border-bottom: 1px solid var(--color-jr-border);
  color: var(--color-jr-text);
  vertical-align: middle;
}

.jr-wip__data-row:hover td {
  background: color-mix(
    in srgb,
    var(--color-jr-primary) 4%,
    var(--color-jr-surface)
  );
}

.jr-wip__row--terminal {
  opacity: 0.75;
}

.jr-wip__col-age {
  text-align: right;
}

.jr-wip__order-link {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--color-jr-primary);
  text-decoration: none;
}

.jr-wip__order-link:hover {
  text-decoration: underline;
}

.jr-wip__num {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.jr-wip__muted {
  color: var(--color-jr-muted);
}

.jr-wip__age {
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--color-jr-muted);
}

.jr-wip__age--warn {
  color: var(--color-jr-warning-text);
  font-weight: 600;
}

.jr-wip__age--danger {
  color: var(--color-jr-danger-text);
  font-weight: 600;
}

.jr-wip__pager {
  border-top: 1px solid var(--color-jr-border);
}

/* Mobile grouped scan list */
.jr-wip__mobile-groups {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.jr-wip__mobile-group {
  border: 1px solid var(--color-jr-border);
  border-radius: var(--radius-jr-panel);
  background: var(--color-jr-surface);
  overflow: hidden;
}

.jr-wip__mobile-group-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.65rem 0.75rem;
  background: var(--color-jr-surface-muted);
  border-bottom: 1px solid var(--color-jr-border);
}

.jr-wip__group-title-wrap {
  min-width: 0;
  flex: 1;
}

.jr-wip__group-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.jr-wip__rows {
  list-style: none;
  margin: 0;
  padding: 0;
}

.jr-wip__row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.65rem 0.75rem;
  border-bottom: 1px solid var(--color-jr-border);
}

.jr-wip__row:last-child {
  border-bottom: none;
}

.jr-wip__row-main {
  min-width: 0;
  flex: 1;
}

.jr-wip__row-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
}

.jr-wip__meta {
  margin: 0.25rem 0 0;
  font-size: 0.75rem;
  color: var(--color-jr-muted);
}

.jr-wip__row-aside {
  flex-shrink: 0;
}
</style>
