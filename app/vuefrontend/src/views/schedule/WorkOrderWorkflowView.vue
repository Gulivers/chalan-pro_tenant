<template>
  <JRPage class="jr-wo-wf">
    <JRPageHeader
      :title="$t('woWorkflow.title')"
      :description="isMobile ? '' : $t('woWorkflow.description')">
      <template #actions>
        <JRButton
          v-if="activeTab === 'statuses' && canAddStatus"
          type="button"
          @click="openCreateStatus">
          {{ $t('woWorkflow.newStatus') }}
        </JRButton>
        <JRButton
          v-else-if="activeTab === 'checklists' && canAddTemplate"
          type="button"
          @click="openCreateTemplate">
          {{ $t('woWorkflow.newTemplate') }}
        </JRButton>
      </template>
    </JRPageHeader>

    <Tabs v-model:value="activeTab" class="jr-wo-wf__tabs">
      <TabList>
        <Tab v-if="canViewStatus" value="statuses">
          {{ $t('woWorkflow.tabStatuses') }}
        </Tab>
        <Tab v-if="canViewTemplate" value="checklists">
          {{ $t('woWorkflow.tabChecklists') }}
        </Tab>
      </TabList>

      <TabPanels>
        <!-- TAB 1: Work Order Statuses -->
        <TabPanel v-if="canViewStatus" value="statuses">
          <JRToolbar>
            <template #start>
              <div class="jr-wo-wf__search">
                <label class="jr-sr-only" for="wo-status-search">
                  {{ $t('woWorkflow.searchStatusesLabel') }}
                </label>
                <span class="jr-wo-wf__search-icon" aria-hidden="true">
                  <SearchIcon />
                </span>
                <JRInput
                  inputId="wo-status-search"
                  v-model="statusSearch"
                  type="search"
                  :placeholder="$t('woWorkflow.searchStatusesPlaceholder')"
                  autocomplete="off" />
              </div>
            </template>

            <template v-if="!isMobile" #stats>
              <div class="jr-wo-wf__summary" aria-live="polite">
                <JRBadge
                  :value="$t('common.badgeTotal', { count: statusStats.total })"
                  severity="secondary" />
                <JRBadge
                  :value="$t('common.badgeActive', { count: statusStats.active })"
                  :severity="statusStats.active > 0 ? 'success' : 'secondary'" />
              </div>
            </template>

            <template #actions>
              <template v-if="!isMobile">
                <JRButton
                  type="button"
                  variant="ghost"
                  size="sm"
                  @click="loadStatuses">
                  <RefreshIcon />
                  {{ $t('common.refresh') }}
                </JRButton>
              </template>
              <template v-else>
                <button
                  id="wo-status-tools-btn"
                  type="button"
                  class="jr-icon-btn"
                  :aria-label="$t('common.listTools')"
                  aria-haspopup="menu"
                  :aria-expanded="statusToolsOpen ? 'true' : 'false'"
                  aria-controls="wo-status-tools-menu"
                  @click="toggleStatusTools">
                  <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">
                    <circle cx="8" cy="3" r="1.4" />
                    <circle cx="8" cy="8" r="1.4" />
                    <circle cx="8" cy="13" r="1.4" />
                  </svg>
                </button>
                <Menu
                  id="wo-status-tools-menu"
                  ref="statusToolsMenu"
                  class="jr-overlay jr-row-menu"
                  :model="statusToolsModel"
                  :popup="true"
                  :ariaLabel="$t('common.listTools')"
                  @show="statusToolsOpen = true"
                  @hide="statusToolsOpen = false" />
              </template>
            </template>
          </JRToolbar>

          <!-- Phone scan list -->
          <div v-if="isMobile" class="jr-wo-wf__mobile">
            <p v-if="statusesLoading && !statuses.length" class="jr-wo-wf__loading">
              {{ $t('common.loading') }}
            </p>
            <JREmptyState
              v-else-if="!filteredStatuses.length"
              :title="statusEmptyTitle"
              :description="statusEmptyDesc">
              <JRButton
                v-if="statusSearch.trim()"
                type="button"
                variant="ghost"
                size="sm"
                @click="statusSearch = ''">
                {{ $t('common.clearSearch') }}
              </JRButton>
              <JRButton
                v-else-if="statusesError"
                type="button"
                variant="ghost"
                size="sm"
                @click="loadStatuses">
                {{ $t('common.refresh') }}
              </JRButton>
            </JREmptyState>
            <ul v-else class="jr-wo-wf__rows" :aria-busy="statusesLoading ? 'true' : 'false'">
              <li v-for="item in filteredStatuses" :key="item.id" class="jr-wo-row">
                <div class="jr-wo-row__main">
                  <div class="jr-wo-row__title">
                    <span class="jr-wo-row__seq">#{{ item.sequence }}</span>
                    <span class="jr-wo-row__name">{{ item.name }}</span>
                  </div>
                  <p class="jr-wo-row__meta">{{ item.code }}</p>
                  <div class="jr-wo-row__badges">
                    <JRBadge
                      v-if="item.is_initial"
                      :value="$t('woWorkflow.badgeInitial')"
                      severity="info" />
                    <JRBadge
                      v-if="item.is_terminal"
                      :value="$t('woWorkflow.badgeTerminal')"
                      severity="success" />
                    <JRBadge
                      v-if="item.requires_inspection_ready"
                      :value="$t('woWorkflow.badgeInspectionGate')"
                      severity="warn" />
                    <JRBadge
                      v-if="item.requires_completion_ready"
                      :value="$t('woWorkflow.badgeCompletionGate')"
                      severity="warn" />
                  </div>
                </div>
                <div class="jr-wo-row__aside">
                  <JRBadge
                    :value="item.is_active ? $t('common.active') : $t('common.inactive')"
                    :severity="item.is_active ? 'success' : 'secondary'" />
                  <JRRowActions
                    v-if="hasStatusRowActions"
                    :actions="getStatusRowActions(item)"
                    :compact="true"
                    :entity-label="item.name" />
                </div>
              </li>
            </ul>
          </div>

          <!-- Tablet / Desktop table -->
          <div v-else class="jr-wo-wf__table">
            <JRDataTable
              :value="filteredStatuses"
              :loading="statusesLoading"
              dataKey="id"
              :paginator="false">
              <template #empty>
                <JREmptyState :title="statusEmptyTitle" :description="statusEmptyDesc">
                  <JRButton
                    v-if="statusSearch.trim()"
                    type="button"
                    variant="ghost"
                    size="sm"
                    @click="statusSearch = ''">
                    {{ $t('common.clearSearch') }}
                  </JRButton>
                  <JRButton
                    v-else-if="statusesError"
                    type="button"
                    variant="ghost"
                    size="sm"
                    @click="loadStatuses">
                    {{ $t('common.refresh') }}
                  </JRButton>
                </JREmptyState>
              </template>

              <Column field="sequence" :header="$t('woWorkflow.colSeq')" sortable style="width: 5.5rem">
                <template #body="{ data }">
                  <span class="jr-wo-wf__num">{{ data.sequence }}</span>
                </template>
              </Column>

              <Column field="name" :header="$t('woWorkflow.colStatus')" sortable>
                <template #body="{ data }">
                  <div class="jr-wo-wf__cell-stack">
                    <span class="jr-wo-wf__primary-text">{{ data.name }}</span>
                    <span class="jr-wo-wf__sub-text">{{ data.code }}</span>
                  </div>
                </template>
              </Column>

              <Column :header="$t('woWorkflow.colRoles')">
                <template #body="{ data }">
                  <div class="jr-wo-wf__badges">
                    <JRBadge
                      v-if="data.is_initial"
                      :value="$t('woWorkflow.badgeInitial')"
                      severity="info" />
                    <JRBadge
                      v-if="data.is_terminal"
                      :value="$t('woWorkflow.badgeTerminal')"
                      severity="success" />
                    <JRBadge
                      v-if="data.requires_inspection_ready"
                      :value="$t('woWorkflow.badgeInspectionGate')"
                      severity="warn" />
                    <JRBadge
                      v-if="data.requires_completion_ready"
                      :value="$t('woWorkflow.badgeCompletionGate')"
                      severity="warn" />
                    <span
                      v-if="!data.is_initial && !data.is_terminal && !data.requires_inspection_ready && !data.requires_completion_ready"
                      class="jr-wo-wf__dash">—</span>
                  </div>
                </template>
              </Column>

              <Column field="is_active" :header="$t('common.status')" sortable style="width: 7rem">
                <template #body="{ data }">
                  <JRBadge
                    :value="data.is_active ? $t('common.active') : $t('common.inactive')"
                    :severity="data.is_active ? 'success' : 'secondary'" />
                </template>
              </Column>

              <Column
                v-if="hasStatusRowActions"
                :header="$t('common.actions')"
                headerClass="jr-col-actions"
                bodyClass="jr-col-actions"
                style="width: 11rem">
                <template #body="{ data }">
                  <JRRowActions
                    :actions="getStatusRowActions(data)"
                    :compact="isTablet"
                    :entity-label="data.name" />
                </template>
              </Column>
            </JRDataTable>
          </div>
        </TabPanel>

        <!-- TAB 2: Progress Checklists -->
        <TabPanel v-if="canViewTemplate" value="checklists">
          <JRToolbar>
            <template #start>
              <div class="jr-wo-wf__search">
                <label class="jr-sr-only" for="wo-tpl-search">
                  {{ $t('woWorkflow.searchTemplatesLabel') }}
                </label>
                <span class="jr-wo-wf__search-icon" aria-hidden="true">
                  <SearchIcon />
                </span>
                <JRInput
                  inputId="wo-tpl-search"
                  v-model="templateSearch"
                  type="search"
                  :placeholder="$t('woWorkflow.searchTemplatesPlaceholder')"
                  autocomplete="off" />
              </div>
            </template>

            <template v-if="!isMobile" #stats>
              <div class="jr-wo-wf__summary" aria-live="polite">
                <JRBadge
                  :value="$t('common.badgeTotal', { count: templateStats.total })"
                  severity="secondary" />
                <JRBadge
                  :value="$t('common.badgeActive', { count: templateStats.active })"
                  :severity="templateStats.active > 0 ? 'success' : 'secondary'" />
              </div>
            </template>

            <template #actions>
              <template v-if="!isMobile">
                <JRButton
                  type="button"
                  variant="ghost"
                  size="sm"
                  @click="loadTemplates">
                  <RefreshIcon />
                  {{ $t('common.refresh') }}
                </JRButton>
              </template>
              <template v-else>
                <button
                  id="wo-tpl-tools-btn"
                  type="button"
                  class="jr-icon-btn"
                  :aria-label="$t('common.listTools')"
                  aria-haspopup="menu"
                  :aria-expanded="templateToolsOpen ? 'true' : 'false'"
                  aria-controls="wo-tpl-tools-menu"
                  @click="toggleTemplateTools">
                  <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">
                    <circle cx="8" cy="3" r="1.4" />
                    <circle cx="8" cy="8" r="1.4" />
                    <circle cx="8" cy="13" r="1.4" />
                  </svg>
                </button>
                <Menu
                  id="wo-tpl-tools-menu"
                  ref="templateToolsMenu"
                  class="jr-overlay jr-row-menu"
                  :model="templateToolsModel"
                  :popup="true"
                  :ariaLabel="$t('common.listTools')"
                  @show="templateToolsOpen = true"
                  @hide="templateToolsOpen = false" />
              </template>
            </template>
          </JRToolbar>

          <!-- Phone scan list -->
          <div v-if="isMobile" class="jr-wo-wf__mobile">
            <p v-if="templatesLoading && !templates.length" class="jr-wo-wf__loading">
              {{ $t('common.loading') }}
            </p>
            <JREmptyState
              v-else-if="!filteredTemplates.length"
              :title="templateEmptyTitle"
              :description="templateEmptyDesc">
              <JRButton
                v-if="templateSearch.trim()"
                type="button"
                variant="ghost"
                size="sm"
                @click="templateSearch = ''">
                {{ $t('common.clearSearch') }}
              </JRButton>
              <JRButton
                v-else-if="templatesError"
                type="button"
                variant="ghost"
                size="sm"
                @click="loadTemplates">
                {{ $t('common.refresh') }}
              </JRButton>
            </JREmptyState>
            <ul v-else class="jr-wo-wf__rows" :aria-busy="templatesLoading ? 'true' : 'false'">
              <li v-for="item in filteredTemplates" :key="item.id" class="jr-wo-row">
                <div class="jr-wo-row__main">
                  <button
                    v-if="canViewItems"
                    type="button"
                    class="jr-wo-row__name jr-wo-row__name--link"
                    @click="openItemsDrawer(item)">
                    {{ item.name }}
                  </button>
                  <span v-else class="jr-wo-row__name">{{ item.name }}</span>
                  <p class="jr-wo-row__meta">
                    {{ item.category_name || $t('woWorkflow.generalCategory') }}
                    ·
                    {{ $t('woWorkflow.itemsCountBadge', { count: (item.items || []).length }) }}
                  </p>
                  <div class="jr-wo-row__badges">
                    <JRBadge
                      v-if="item.is_expected_for_work_account"
                      :value="$t('woWorkflow.badgeExpected')"
                      severity="info" />
                  </div>
                </div>
                <div class="jr-wo-row__aside">
                  <JRBadge
                    :value="item.is_active ? $t('common.active') : $t('common.inactive')"
                    :severity="item.is_active ? 'success' : 'secondary'" />
                  <JRRowActions
                    v-if="hasTemplateRowActions"
                    :actions="getTemplateRowActions(item)"
                    :compact="true"
                    :entity-label="item.name" />
                </div>
              </li>
            </ul>
          </div>

          <!-- Tablet / Desktop table -->
          <div v-else class="jr-wo-wf__table">
            <JRDataTable
              :value="filteredTemplates"
              :loading="templatesLoading"
              dataKey="id"
              :paginator="false">
              <template #empty>
                <JREmptyState :title="templateEmptyTitle" :description="templateEmptyDesc">
                  <JRButton
                    v-if="templateSearch.trim()"
                    type="button"
                    variant="ghost"
                    size="sm"
                    @click="templateSearch = ''">
                    {{ $t('common.clearSearch') }}
                  </JRButton>
                  <JRButton
                    v-else-if="templatesError"
                    type="button"
                    variant="ghost"
                    size="sm"
                    @click="loadTemplates">
                    {{ $t('common.refresh') }}
                  </JRButton>
                </JREmptyState>
              </template>

              <Column field="name" :header="$t('woWorkflow.colTemplate')" sortable>
                <template #body="{ data }">
                  <div class="jr-wo-wf__cell-stack">
                    <button
                      v-if="canViewItems"
                      type="button"
                      class="jr-wo-wf__link"
                      @click="openItemsDrawer(data)">
                      {{ data.name }}
                    </button>
                    <span v-else class="jr-wo-wf__primary-text">{{ data.name }}</span>
                    <span v-if="data.description" class="jr-wo-wf__sub-text">
                      {{ data.description }}
                    </span>
                  </div>
                </template>
              </Column>

              <Column field="category_name" :header="$t('woWorkflow.colCategory')" sortable>
                <template #body="{ data }">
                  <JRBadge
                    :value="data.category_name || $t('woWorkflow.generalCategory')"
                    :severity="data.category_name ? 'info' : 'secondary'" />
                </template>
              </Column>

              <Column :header="$t('woWorkflow.colRollup')" style="width: 9rem">
                <template #body="{ data }">
                  <JRBadge
                    :value="data.is_expected_for_work_account ? $t('woWorkflow.badgeExpected') : $t('woWorkflow.badgeOptional')"
                    :severity="data.is_expected_for_work_account ? 'info' : 'secondary'" />
                </template>
              </Column>

              <Column :header="$t('woWorkflow.colItems')" style="width: 7rem">
                <template #body="{ data }">
                  <span class="jr-wo-wf__num">{{ (data.items || []).length }}</span>
                </template>
              </Column>

              <Column field="is_active" :header="$t('common.status')" sortable style="width: 7rem">
                <template #body="{ data }">
                  <JRBadge
                    :value="data.is_active ? $t('common.active') : $t('common.inactive')"
                    :severity="data.is_active ? 'success' : 'secondary'" />
                </template>
              </Column>

              <Column
                v-if="hasTemplateRowActions"
                :header="$t('common.actions')"
                headerClass="jr-col-actions"
                bodyClass="jr-col-actions"
                style="width: 15rem">
                <template #body="{ data }">
                  <JRRowActions
                    :actions="getTemplateRowActions(data)"
                    :compact="isTablet"
                    :entity-label="data.name" />
                </template>
              </Column>
            </JRDataTable>
          </div>
        </TabPanel>
      </TabPanels>
    </Tabs>

    <!-- Status Create / Edit Drawer -->
    <JRDrawer
      class="jr-wo-wf-drawer"
      :visible="statusDrawerVisible"
      :header="editingStatusId ? $t('woWorkflow.editStatusTitle') : $t('woWorkflow.newStatusTitle')"
      position="right"
      @update:visible="statusDrawerVisible = $event">
      <form
        id="wo-status-form"
        class="jr-wo-wf__form"
        novalidate
        @submit.prevent="saveStatus">
        <div
          v-if="statusFormBanner"
          ref="statusBannerEl"
          class="jr-wo-wf__banner"
          role="alert"
          tabindex="-1">
          {{ statusFormBanner }}
        </div>

        <Message
          v-if="editingStatusId"
          severity="info"
          :closable="false">
          {{ $t('woWorkflow.statusEditRule') }}
        </Message>

        <div class="jr-wo-wf__grid-2">
          <JRField
            :label="$t('woWorkflow.fieldSequence')"
            :error="statusErrors.sequence"
            inputId="wo-st-seq"
            required>
            <template #default="{ invalid, describedby }">
              <JRInput
                inputId="wo-st-seq"
                v-model="statusForm.sequence"
                type="number"
                min="1"
                step="1"
                :invalid="invalid"
                :aria-describedby="describedby || undefined" />
            </template>
          </JRField>

          <JRField
            :label="$t('woWorkflow.fieldCode')"
            :error="statusErrors.code"
            :hint="$t('woWorkflow.statusCodeHint')"
            inputId="wo-st-code"
            required>
            <template #default="{ invalid, describedby }">
              <JRInput
                inputId="wo-st-code"
                v-model="statusForm.code"
                maxlength="64"
                autocomplete="off"
                :invalid="invalid"
                :aria-describedby="describedby || undefined"
                @update:modelValue="statusCodeTouched = true" />
            </template>
          </JRField>
        </div>

        <JRField
          :label="$t('woWorkflow.fieldName')"
          :error="statusErrors.name"
          inputId="wo-st-name"
          required>
          <template #default="{ invalid, describedby }">
            <JRInput
              inputId="wo-st-name"
              v-model="statusForm.name"
              maxlength="120"
              :invalid="invalid"
              :aria-describedby="describedby || undefined"
              @update:modelValue="onStatusNameInput" />
          </template>
        </JRField>

        <JRField
          :label="$t('woWorkflow.fieldDescription')"
          :error="statusErrors.description"
          inputId="wo-st-desc">
          <template #default="{ invalid, describedby }">
            <JRTextarea
              inputId="wo-st-desc"
              v-model="statusForm.description"
              :rows="3"
              :invalid="invalid"
              :aria-describedby="describedby || undefined" />
          </template>
        </JRField>

        <div class="jr-wo-wf__checks">
          <JRCheckbox
            inputId="wo-st-initial"
            v-model="statusForm.is_initial"
            :label="$t('woWorkflow.fieldIsInitial')" />
          <p v-if="statusErrors.is_initial" class="jr-field__error" role="alert">
            {{ statusErrors.is_initial }}
          </p>

          <Message
            v-if="statusForm.is_initial"
            severity="info"
            :closable="false">
            {{ $t('woWorkflow.initialStatusRule') }}
          </Message>

          <JRCheckbox
            inputId="wo-st-terminal"
            v-model="statusForm.is_terminal"
            :label="$t('woWorkflow.fieldIsTerminal')" />
          <JRCheckbox
            inputId="wo-st-req-insp"
            v-model="statusForm.requires_inspection_ready"
            :label="$t('woWorkflow.fieldReqInspectionReady')" />
          <JRCheckbox
            inputId="wo-st-req-comp"
            v-model="statusForm.requires_completion_ready"
            :label="$t('woWorkflow.fieldReqCompletionReady')" />
          <JRCheckbox
            inputId="wo-st-active"
            v-model="statusForm.is_active"
            :label="$t('common.active')" />
        </div>
      </form>

      <template #footer>
        <div class="jr-wo-wf__drawer-footer">
          <JRButton
            type="button"
            variant="secondary"
            :disabled="statusSaving"
            @click="statusDrawerVisible = false">
            {{ $t('common.cancel') }}
          </JRButton>
          <JRButton
            type="submit"
            form="wo-status-form"
            :disabled="statusSaving">
            {{ statusSaving ? $t('common.saving') : $t('common.save') }}
          </JRButton>
        </div>
      </template>
    </JRDrawer>

    <!-- Template Create / Edit Drawer -->
    <JRDrawer
      class="jr-wo-wf-drawer"
      :visible="templateDrawerVisible"
      :header="editingTemplateId ? $t('woWorkflow.editTemplateTitle') : $t('woWorkflow.newTemplateTitle')"
      position="right"
      @update:visible="templateDrawerVisible = $event">
      <form
        id="wo-template-form"
        class="jr-wo-wf__form"
        novalidate
        @submit.prevent="saveTemplate">
        <div
          v-if="templateFormBanner"
          ref="templateBannerEl"
          class="jr-wo-wf__banner"
          role="alert"
          tabindex="-1">
          {{ templateFormBanner }}
        </div>

        <JRField
          :label="$t('woWorkflow.fieldName')"
          :error="templateErrors.name"
          inputId="wo-tpl-name"
          required>
          <template #default="{ invalid, describedby }">
            <JRInput
              inputId="wo-tpl-name"
              v-model="templateForm.name"
              maxlength="120"
              :invalid="invalid"
              :aria-describedby="describedby || undefined" />
          </template>
        </JRField>

        <JRField
          :label="$t('woWorkflow.colCategory')"
          :error="templateErrors.category"
          :hint="$t('woWorkflow.templateCategoryHint')"
          inputId="wo-tpl-cat"
          :useFor="false">
          <template #default="{ invalid, describedby, labelledby }">
            <JRSelect
              inputId="wo-tpl-cat"
              v-model="templateForm.category"
              :options="categoryOptions"
              optionLabel="label"
              optionValue="value"
              :placeholder="$t('woWorkflow.generalCategory')"
              :showClear="true"
              :filter="true"
              :invalid="invalid"
              :ariaLabelledby="labelledby"
              :ariaDescribedby="describedby || undefined" />
          </template>
        </JRField>

        <JRField
          :label="$t('woWorkflow.fieldDescription')"
          :error="templateErrors.description"
          inputId="wo-tpl-desc">
          <template #default="{ invalid, describedby }">
            <JRTextarea
              inputId="wo-tpl-desc"
              v-model="templateForm.description"
              :rows="3"
              :invalid="invalid"
              :aria-describedby="describedby || undefined" />
          </template>
        </JRField>

        <div class="jr-wo-wf__checks">
          <JRCheckbox
            inputId="wo-tpl-expected"
            v-model="templateForm.is_expected_for_work_account"
            :label="$t('woWorkflow.fieldExpectedForWorkAccount')" />
          <p class="jr-field__hint">{{ $t('woWorkflow.expectedHint') }}</p>

          <JRCheckbox
            inputId="wo-tpl-active"
            v-model="templateForm.is_active"
            :label="$t('common.active')" />
        </div>
      </form>

      <template #footer>
        <div class="jr-wo-wf__drawer-footer">
          <JRButton
            type="button"
            variant="secondary"
            :disabled="templateSaving"
            @click="templateDrawerVisible = false">
            {{ $t('common.cancel') }}
          </JRButton>
          <JRButton
            type="submit"
            form="wo-template-form"
            :disabled="templateSaving">
            {{ templateSaving ? $t('common.saving') : $t('common.save') }}
          </JRButton>
        </div>
      </template>
    </JRDrawer>

    <!-- Checklist Items Drawer -->
    <WorkOrderProgressItemsDrawer
      :visible="itemsDrawerVisible"
      :template="selectedTemplate"
      @update:visible="itemsDrawerVisible = $event"
      @changed="onItemsChanged" />

    <!-- Delete Confirmation Dialog -->
    <JRDialog
      :visible="deleteDialogVisible"
      :header="deleteDialogHeader"
      :message="deleteDialogMessage"
      :cancelLabel="$t('common.cancel')"
      :confirmLabel="$t('common.delete')"
      confirmVariant="danger"
      :confirmDisabled="deleteBusy"
      @update:visible="deleteDialogVisible = $event"
      @confirm="confirmDelete" />
  </JRPage>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick, getCurrentInstance } from "vue";
import { useRoute, useRouter } from "vue-router";
import axios from "axios";
import Column from "primevue/column";
import Menu from "primevue/menu";
import Message from "primevue/message";
import Tab from "primevue/tab";
import TabList from "primevue/tablist";
import TabPanel from "primevue/tabpanel";
import TabPanels from "primevue/tabpanels";
import Tabs from "primevue/tabs";
import ListIcon from "@primevue/icons/bars";
import PencilIcon from "@primevue/icons/pencil";
import RefreshIcon from "@primevue/icons/refresh";
import SearchIcon from "@primevue/icons/search";
import TrashIcon from "@primevue/icons/trash";
import {
  JRPage,
  JRPageHeader,
  JRToolbar,
  JRDataTable,
  JRRowActions,
  JRButton,
  JRBadge,
  JRInput,
  JRSelect,
  JRTextarea,
  JRCheckbox,
  JRField,
  JRDrawer,
  JRDialog,
  JREmptyState,
} from "@ui";
import WorkOrderProgressItemsDrawer from "@components/schedule/WorkOrderProgressItemsDrawer.vue";

const STATUSES_ENDPOINT = "/api/work-order-statuses/";
const TEMPLATES_ENDPOINT = "/api/work-order-progress-templates/";
const CATEGORIES_ENDPOINT = "/api/categories/";

const PHONE_MQ = "(max-width: 767px)";
const TABLET_MQ = "(min-width: 768px) and (max-width: 1023px)";

const { proxy } = getCurrentInstance();
const route = useRoute();
const router = useRouter();

// Permissions
const canViewStatus = computed(() => !!proxy?.hasPermission?.("appschedule.view_workorderstatus"));
const canAddStatus = computed(() => !!proxy?.hasPermission?.("appschedule.add_workorderstatus"));
const canChangeStatus = computed(() => !!proxy?.hasPermission?.("appschedule.change_workorderstatus"));
const canDeleteStatus = computed(() => !!proxy?.hasPermission?.("appschedule.delete_workorderstatus"));

const canViewTemplate = computed(() => !!proxy?.hasPermission?.("appschedule.view_workorderprogresstemplate"));
const canAddTemplate = computed(() => !!proxy?.hasPermission?.("appschedule.add_workorderprogresstemplate"));
const canChangeTemplate = computed(() => !!proxy?.hasPermission?.("appschedule.change_workorderprogresstemplate"));
const canDeleteTemplate = computed(() => !!proxy?.hasPermission?.("appschedule.delete_workorderprogresstemplate"));
const canViewItems = computed(() => !!proxy?.hasPermission?.("appschedule.view_workorderprogressitem"));

const hasStatusRowActions = computed(() => canChangeStatus.value || canDeleteStatus.value);
const hasTemplateRowActions = computed(
  () => canViewItems.value || canChangeTemplate.value || canDeleteTemplate.value
);

// Viewport breakpoints
const isMobile = ref(false);
const isTablet = ref(false);
let phoneQuery = null;
let tabletQuery = null;

function syncViewport() {
  isMobile.value = !!phoneQuery?.matches;
  isTablet.value = !!tabletQuery?.matches;
}

// Tabs — default always to "statuses" unless ?tab=checklists is explicitly requested
const activeTab = ref(
  String(route.query.tab || "").toLowerCase() === "checklists" && canViewTemplate.value
    ? "checklists"
    : "statuses"
);

// Statuses state
const statuses = ref([]);
const statusesLoading = ref(false);
const statusesError = ref(false);
const statusSearch = ref("");
const statusToolsMenu = ref(null);
const statusToolsOpen = ref(false);

const statusToolsModel = computed(() => [
  {
    label: proxy?.$t?.("common.refresh") || "Refresh",
    command: () => loadStatuses(),
  },
]);

function toggleStatusTools(event) {
  statusToolsMenu.value?.toggle(event);
}

const filteredStatuses = computed(() => {
  const q = statusSearch.value.trim().toLowerCase();
  const base = [...statuses.value].sort(
    (a, b) => (a.sequence ?? 0) - (b.sequence ?? 0) || a.id - b.id
  );
  if (!q) return base;
  return base.filter(
    (s) =>
      String(s.name || "").toLowerCase().includes(q) ||
      String(s.code || "").toLowerCase().includes(q) ||
      String(s.description || "").toLowerCase().includes(q)
  );
});

const statusStats = computed(() => ({
  total: statuses.value.length,
  active: statuses.value.filter((s) => s.is_active).length,
}));

const statusEmptyTitle = computed(() => {
  if (statusesError.value) return proxy?.$t?.("woWorkflow.emptyStatusesError");
  if (statusSearch.value.trim()) return proxy?.$t?.("woWorkflow.emptyStatusesSearch");
  return proxy?.$t?.("woWorkflow.emptyStatusesNone");
});

const statusEmptyDesc = computed(() => {
  if (statusesError.value) return proxy?.$t?.("woWorkflow.emptyLoadErrorDesc");
  if (statusSearch.value.trim()) {
    return proxy?.$t?.("woWorkflow.emptySearchDesc", { query: statusSearch.value.trim() });
  }
  return proxy?.$t?.("woWorkflow.emptyStatusesDesc");
});

// Templates state
const templates = ref([]);
const templatesLoading = ref(false);
const templatesError = ref(false);
const templateSearch = ref("");
const templateToolsMenu = ref(null);
const templateToolsOpen = ref(false);
const categories = ref([]);

const templateToolsModel = computed(() => [
  {
    label: proxy?.$t?.("common.refresh") || "Refresh",
    command: () => loadTemplates(),
  },
]);

function toggleTemplateTools(event) {
  templateToolsMenu.value?.toggle(event);
}

const filteredTemplates = computed(() => {
  const q = templateSearch.value.trim().toLowerCase();
  const base = [...templates.value].sort((a, b) =>
    String(a.name || "").localeCompare(String(b.name || ""))
  );
  if (!q) return base;
  return base.filter(
    (t) =>
      String(t.name || "").toLowerCase().includes(q) ||
      String(t.category_name || "").toLowerCase().includes(q) ||
      String(t.description || "").toLowerCase().includes(q)
  );
});

const templateStats = computed(() => ({
  total: templates.value.length,
  active: templates.value.filter((t) => t.is_active).length,
}));

const templateEmptyTitle = computed(() => {
  if (templatesError.value) return proxy?.$t?.("woWorkflow.emptyTemplatesError");
  if (templateSearch.value.trim()) return proxy?.$t?.("woWorkflow.emptyTemplatesSearch");
  return proxy?.$t?.("woWorkflow.emptyTemplatesNone");
});

const templateEmptyDesc = computed(() => {
  if (templatesError.value) return proxy?.$t?.("woWorkflow.emptyLoadErrorDesc");
  if (templateSearch.value.trim()) {
    return proxy?.$t?.("woWorkflow.emptySearchDesc", { query: templateSearch.value.trim() });
  }
  return proxy?.$t?.("woWorkflow.emptyTemplatesDesc");
});

const categoryOptions = computed(() =>
  categories.value.map((c) => ({ label: c.name, value: c.id }))
);

// Loaders
async function loadStatuses() {
  if (!canViewStatus.value) return;
  statusesLoading.value = true;
  statusesError.value = false;
  try {
    const { data } = await axios.get(STATUSES_ENDPOINT);
    statuses.value = Array.isArray(data) ? data : data?.results || [];
  } catch (err) {
    statusesError.value = true;
    statuses.value = [];
    proxy?.notifyToastError?.(
      err?.response?.data?.detail || proxy?.$t?.("woWorkflow.emptyStatusesError")
    );
  } finally {
    statusesLoading.value = false;
  }
}

async function loadTemplates() {
  if (!canViewTemplate.value) return;
  templatesLoading.value = true;
  templatesError.value = false;
  try {
    const { data } = await axios.get(TEMPLATES_ENDPOINT);
    templates.value = Array.isArray(data) ? data : data?.results || [];
    if (selectedTemplate.value) {
      const fresh = templates.value.find((t) => t.id === selectedTemplate.value.id);
      if (fresh) selectedTemplate.value = fresh;
    }
  } catch (err) {
    templatesError.value = true;
    templates.value = [];
    proxy?.notifyToastError?.(
      err?.response?.data?.detail || proxy?.$t?.("woWorkflow.emptyTemplatesError")
    );
  } finally {
    templatesLoading.value = false;
  }
}

async function loadCategories() {
  try {
    const { data } = await axios.get(CATEGORIES_ENDPOINT);
    categories.value = Array.isArray(data) ? data : data?.results || [];
  } catch {
    categories.value = [];
  }
}

// Row actions
function getStatusRowActions(item) {
  const actions = [];
  if (canChangeStatus.value) {
    actions.push({
      key: "edit",
      label: proxy?.$t?.("common.edit") || "Edit",
      severity: "primary",
      icon: PencilIcon,
      command: () => openEditStatus(item),
    });
  } else {
    actions.push({
      key: "edit-placeholder",
      label: proxy?.$t?.("common.edit") || "Edit",
      severity: "primary",
      icon: PencilIcon,
      disabled: true,
      placeholder: true,
      buttonClass: "jr-row-actions__btn--placeholder",
      command: () => {},
    });
  }
  if (canDeleteStatus.value) {
    actions.push({
      key: "delete",
      label: proxy?.$t?.("common.delete") || "Delete",
      severity: "danger",
      icon: TrashIcon,
      command: () => askDelete("status", item),
    });
  } else {
    actions.push({
      key: "delete-placeholder",
      label: proxy?.$t?.("common.delete") || "Delete",
      severity: "danger",
      icon: TrashIcon,
      disabled: true,
      placeholder: true,
      buttonClass: "jr-row-actions__btn--placeholder",
      command: () => {},
    });
  }
  return actions;
}

function getTemplateRowActions(item) {
  const actions = [];
  if (canViewItems.value) {
    actions.push({
      key: "items",
      label: proxy?.$t?.("woWorkflow.actionItems") || "Items",
      severity: "secondary",
      icon: ListIcon,
      command: () => openItemsDrawer(item),
    });
  }
  if (canChangeTemplate.value) {
    actions.push({
      key: "edit",
      label: proxy?.$t?.("common.edit") || "Edit",
      severity: "primary",
      icon: PencilIcon,
      command: () => openEditTemplate(item),
    });
  } else {
    actions.push({
      key: "edit-placeholder",
      label: proxy?.$t?.("common.edit") || "Edit",
      severity: "primary",
      icon: PencilIcon,
      disabled: true,
      placeholder: true,
      buttonClass: "jr-row-actions__btn--placeholder",
      command: () => {},
    });
  }
  if (canDeleteTemplate.value) {
    actions.push({
      key: "delete",
      label: proxy?.$t?.("common.delete") || "Delete",
      severity: "danger",
      icon: TrashIcon,
      command: () => askDelete("template", item),
    });
  } else {
    actions.push({
      key: "delete-placeholder",
      label: proxy?.$t?.("common.delete") || "Delete",
      severity: "danger",
      icon: TrashIcon,
      disabled: true,
      placeholder: true,
      buttonClass: "jr-row-actions__btn--placeholder",
      command: () => {},
    });
  }
  return actions;
}

// Status Drawer Form
const statusDrawerVisible = ref(false);
const editingStatusId = ref(null);
const statusCodeTouched = ref(false);
const statusSaving = ref(false);
const statusFormBanner = ref("");
const statusErrors = ref({});
const statusBannerEl = ref(null);

const statusForm = ref({
  sequence: 1,
  code: "",
  name: "",
  description: "",
  is_initial: false,
  is_terminal: false,
  requires_inspection_ready: false,
  requires_completion_ready: false,
  is_active: true,
});

function slugifyCode(text) {
  return String(text || "")
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "")
    .slice(0, 64);
}

function nextStatusSeq() {
  if (!statuses.value.length) return 1;
  return Math.max(...statuses.value.map((s) => Number(s.sequence) || 0)) + 1;
}

function openCreateStatus() {
  editingStatusId.value = null;
  statusCodeTouched.value = false;
  statusErrors.value = {};
  statusFormBanner.value = "";
  statusForm.value = {
    sequence: nextStatusSeq(),
    code: "",
    name: "",
    description: "",
    is_initial: false,
    is_terminal: false,
    requires_inspection_ready: false,
    requires_completion_ready: false,
    is_active: true,
  };
  statusDrawerVisible.value = true;
}

function openEditStatus(item) {
  editingStatusId.value = item.id;
  statusCodeTouched.value = true;
  statusErrors.value = {};
  statusFormBanner.value = "";
  statusForm.value = {
    sequence: item.sequence,
    code: item.code || "",
    name: item.name || "",
    description: item.description || "",
    is_initial: !!item.is_initial,
    is_terminal: !!item.is_terminal,
    requires_inspection_ready: !!item.requires_inspection_ready,
    requires_completion_ready: !!item.requires_completion_ready,
    is_active: item.is_active !== false,
  };
  statusDrawerVisible.value = true;
}

function onStatusNameInput(val) {
  if (!editingStatusId.value && !statusCodeTouched.value) {
    statusForm.value.code = slugifyCode(val);
  }
}

function validateStatusClient() {
  const errs = {};
  const seq = Number(statusForm.value.sequence);
  if (!Number.isInteger(seq) || seq < 1) {
    errs.sequence = proxy?.$t?.("woWorkflow.errSequencePositive");
  }
  if (!String(statusForm.value.code || "").trim()) {
    errs.code = proxy?.$t?.("woWorkflow.errCodeRequired");
  }
  if (!String(statusForm.value.name || "").trim()) {
    errs.name = proxy?.$t?.("woWorkflow.errNameRequired");
  }
  statusErrors.value = errs;
  return Object.keys(errs).length === 0;
}

async function saveStatus() {
  statusFormBanner.value = "";
  if (!validateStatusClient()) return;
  statusSaving.value = true;
  const payload = {
    sequence: Number(statusForm.value.sequence),
    code: String(statusForm.value.code).trim(),
    name: String(statusForm.value.name).trim(),
    description: String(statusForm.value.description || "").trim(),
    is_initial: !!statusForm.value.is_initial,
    is_terminal: !!statusForm.value.is_terminal,
    requires_inspection_ready: !!statusForm.value.requires_inspection_ready,
    requires_completion_ready: !!statusForm.value.requires_completion_ready,
    is_active: !!statusForm.value.is_active,
  };
  try {
    if (editingStatusId.value) {
      await axios.patch(`${STATUSES_ENDPOINT}${editingStatusId.value}/`, payload);
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.statusUpdated"));
    } else {
      await axios.post(STATUSES_ENDPOINT, payload);
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.statusCreated"));
    }
    statusDrawerVisible.value = false;
    await loadStatuses();
  } catch (err) {
    applyDrawerErrors(
      err,
      ["sequence", "code", "name", "description", "is_initial"],
      statusErrors,
      statusFormBanner,
      statusBannerEl
    );
  } finally {
    statusSaving.value = false;
  }
}

// Template Drawer Form
const templateDrawerVisible = ref(false);
const editingTemplateId = ref(null);
const templateSaving = ref(false);
const templateFormBanner = ref("");
const templateErrors = ref({});
const templateBannerEl = ref(null);

const templateForm = ref({
  name: "",
  category: null,
  description: "",
  is_expected_for_work_account: true,
  is_active: true,
});

function openCreateTemplate() {
  editingTemplateId.value = null;
  templateErrors.value = {};
  templateFormBanner.value = "";
  templateForm.value = {
    name: "",
    category: null,
    description: "",
    is_expected_for_work_account: true,
    is_active: true,
  };
  templateDrawerVisible.value = true;
}

function openEditTemplate(item) {
  editingTemplateId.value = item.id;
  templateErrors.value = {};
  templateFormBanner.value = "";
  templateForm.value = {
    name: item.name || "",
    category: item.category ?? null,
    description: item.description || "",
    is_expected_for_work_account: item.is_expected_for_work_account !== false,
    is_active: item.is_active !== false,
  };
  templateDrawerVisible.value = true;
}

function validateTemplateClient() {
  const errs = {};
  if (!String(templateForm.value.name || "").trim()) {
    errs.name = proxy?.$t?.("woWorkflow.errNameRequired");
  }
  templateErrors.value = errs;
  return Object.keys(errs).length === 0;
}

async function saveTemplate() {
  templateFormBanner.value = "";
  if (!validateTemplateClient()) return;
  templateSaving.value = true;
  const payload = {
    name: String(templateForm.value.name).trim(),
    category: templateForm.value.category || null,
    description: String(templateForm.value.description || "").trim(),
    is_expected_for_work_account: !!templateForm.value.is_expected_for_work_account,
    is_active: !!templateForm.value.is_active,
  };
  try {
    if (editingTemplateId.value) {
      await axios.patch(`${TEMPLATES_ENDPOINT}${editingTemplateId.value}/`, payload);
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.templateUpdated"));
    } else {
      await axios.post(TEMPLATES_ENDPOINT, payload);
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.templateCreated"));
    }
    templateDrawerVisible.value = false;
    await loadTemplates();
  } catch (err) {
    applyDrawerErrors(
      err,
      ["name", "category", "description"],
      templateErrors,
      templateFormBanner,
      templateBannerEl
    );
  } finally {
    templateSaving.value = false;
  }
}

function applyDrawerErrors(err, knownFields, errorsRef, bannerRef, bannerElRef) {
  const data = err?.response?.data;
  if (data && typeof data === "object" && !Array.isArray(data)) {
    const next = {};
    const bannerParts = [];
    for (const [key, val] of Object.entries(data)) {
      const msg = Array.isArray(val) ? val.join(" ") : String(val);
      if (knownFields.includes(key)) {
        next[key] = msg;
      } else {
        bannerParts.push(msg);
      }
    }
    errorsRef.value = next;
    bannerRef.value =
      bannerParts.join(" ") ||
      (Object.keys(next).length ? "" : proxy?.$t?.("woWorkflow.saveError"));
  } else if (Array.isArray(data)) {
    bannerRef.value = data.join(" ");
  } else {
    bannerRef.value = proxy?.$t?.("woWorkflow.saveError");
  }
  nextTick(() => {
    if (bannerRef.value && bannerElRef.value) {
      bannerElRef.value.focus();
    }
  });
}

// Checklist Items Drawer
const itemsDrawerVisible = ref(false);
const selectedTemplate = ref(null);

function openItemsDrawer(template) {
  selectedTemplate.value = template;
  itemsDrawerVisible.value = true;
}

function onItemsChanged() {
  loadTemplates();
}

// Delete Confirmation
const deleteDialogVisible = ref(false);
const deleteTarget = ref(null); // { kind: 'status' | 'template', item }
const deleteBusy = ref(false);

const deleteDialogHeader = computed(() => {
  if (!deleteTarget.value) return "";
  return deleteTarget.value.kind === "status"
    ? proxy?.$t?.("woWorkflow.deleteStatusTitle")
    : proxy?.$t?.("woWorkflow.deleteTemplateTitle");
});

const deleteDialogMessage = computed(() => {
  if (!deleteTarget.value) return "";
  const name = deleteTarget.value.item?.name || "";
  return deleteTarget.value.kind === "status"
    ? proxy?.$t?.("woWorkflow.deleteStatusConfirm", { name })
    : proxy?.$t?.("woWorkflow.deleteTemplateConfirm", { name });
});

function askDelete(kind, item) {
  deleteTarget.value = { kind, item };
  deleteDialogVisible.value = true;
}

async function confirmDelete() {
  const target = deleteTarget.value;
  if (!target) return;
  deleteBusy.value = true;
  const url =
    target.kind === "status"
      ? `${STATUSES_ENDPOINT}${target.item.id}/`
      : `${TEMPLATES_ENDPOINT}${target.item.id}/`;
  try {
    await axios.delete(url);
    deleteDialogVisible.value = false;
    deleteTarget.value = null;
    if (target.kind === "status") {
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.statusDeleted"));
      await loadStatuses();
    } else {
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.templateDeleted"));
      await loadTemplates();
    }
  } catch (err) {
    const data = err?.response?.data;
    const msg =
      (Array.isArray(data) ? data.join(" ") : null) ||
      data?.detail ||
      proxy?.$t?.("woWorkflow.deleteError");
    proxy?.notifyToastError?.(msg);
  } finally {
    deleteBusy.value = false;
  }
}

onMounted(() => {
  if (typeof window !== "undefined" && window.matchMedia) {
    phoneQuery = window.matchMedia(PHONE_MQ);
    tabletQuery = window.matchMedia(TABLET_MQ);
    syncViewport();
    phoneQuery.addEventListener("change", syncViewport);
    tabletQuery.addEventListener("change", syncViewport);
  }
  loadStatuses();
  loadTemplates();
  loadCategories();
});

onUnmounted(() => {
  phoneQuery?.removeEventListener("change", syncViewport);
  tabletQuery?.removeEventListener("change", syncViewport);
});
</script>

<style scoped>
.jr-wo-wf__tabs :deep(.p-tabpanels) {
  padding: 0.75rem 0 0;
  background: transparent;
}

.jr-wo-wf__search {
  position: relative;
  width: 100%;
  max-width: 20rem;
}

.jr-wo-wf__search-icon {
  position: absolute;
  left: 0.65rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--color-jr-muted);
  display: inline-flex;
  pointer-events: none;
  z-index: 1;
}

.jr-wo-wf__search :deep(input) {
  padding-left: 2.1rem;
}

.jr-wo-wf__summary {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.jr-wo-wf__loading {
  margin: 0.75rem 0;
  font-size: 0.875rem;
  color: var(--color-jr-muted);
}

.jr-wo-wf__rows {
  list-style: none;
  margin: 0;
  padding: 0;
  border-top: 1px solid var(--color-jr-border);
}

.jr-wo-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.75rem 0.25rem;
  border-bottom: 1px solid var(--color-jr-border);
}

.jr-wo-row__main {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  min-width: 0;
}

.jr-wo-row__title {
  display: flex;
  align-items: baseline;
  gap: 0.35rem;
}

.jr-wo-row__seq {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--color-jr-muted);
  font-variant-numeric: tabular-nums;
}

.jr-wo-row__name {
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--color-jr-text);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-align: left;
}

.jr-wo-row__name--link {
  padding: 0;
  border: 0;
  background: none;
  color: var(--color-jr-primary);
  cursor: pointer;
}

.jr-wo-row__meta {
  margin: 0;
  font-size: 0.75rem;
  color: var(--color-jr-muted);
}

.jr-wo-row__badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
  margin-top: 0.15rem;
}

.jr-wo-row__aside {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  flex-shrink: 0;
}

.jr-wo-wf__table :deep(th.jr-col-actions) {
  text-align: center;
}

.jr-wo-wf__table :deep(td.jr-col-actions) {
  text-align: center;
}

.jr-wo-wf__num {
  font-variant-numeric: tabular-nums;
  font-weight: 600;
  color: var(--color-jr-text);
}

.jr-wo-wf__cell-stack {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  min-width: 0;
}

.jr-wo-wf__primary-text {
  font-weight: 600;
  color: var(--color-jr-text);
}

.jr-wo-wf__link {
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-weight: 600;
  color: var(--color-jr-primary);
  text-align: left;
  cursor: pointer;
}

.jr-wo-wf__link:hover {
  text-decoration: underline;
}

.jr-wo-wf__sub-text {
  font-size: 0.75rem;
  color: var(--color-jr-muted);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 28rem;
}

.jr-wo-wf__badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
}

.jr-wo-wf__dash {
  color: var(--color-jr-muted);
}

.jr-wo-wf__form {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.jr-wo-wf__banner {
  padding: 0.55rem 0.75rem;
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--color-jr-danger-text);
  background: var(--color-jr-danger-subtle);
}

.jr-wo-wf__grid-2 {
  display: grid;
  grid-template-columns: 7rem minmax(0, 1fr);
  gap: 0.75rem;
}

.jr-wo-wf__checks {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding-top: 0.25rem;
}

.jr-wo-wf__drawer-footer {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  width: 100%;
}

@media (max-width: 480px) {
  .jr-wo-wf__grid-2 {
    grid-template-columns: 1fr;
  }
}
</style>

<style>
/* Portal to body — half viewport on desktop/tablet, full width on phone. */
.p-drawer.jr-wo-wf-drawer {
  width: 50vw;
  min-width: 24rem;
}

@media (max-width: 767.98px) {
  .p-drawer.jr-wo-wf-drawer {
    width: 100vw;
    min-width: 0;
    max-width: 100vw;
  }
}
</style>
