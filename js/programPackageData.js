/** Burn & Build program package — build and validate desktop program payloads. */

import { computePlan } from './burnEngine.js';
import { heartRates, profileFromForm } from './profileDataEngine.js';
import { FOODS_CATALOG_VERSION } from './assetVersionData.js';

export const SCHEMA_VERSION = '1.0.0';
export { FOODS_CATALOG_VERSION };
export const PROGRAM_DURATION_DAYS = 56;

export function buildProgramPackage(form, { startDate, programId, label, meta } = {}) {
  const intake = profileFromForm(form);
  const plan = computePlan({
    lbm: intake.leanBodyMass,
    intensity: intake.workIntensity,
    weightTrainingHours: intake.weightTrainingHours,
    cardioHours: intake.cardioHours,
    fatBurningHours: intake.fatBurningHours,
  });
  const createdDate = localDateKey(new Date());

  return {
    schemaVersion: SCHEMA_VERSION,
    packageType: 'burn-and-build-program',
    program: {
      id: programId || crypto.randomUUID(),
      issuedAt: new Date().toISOString(),
      issuedAtLocalDate: localDateKey(new Date()),
      firstSavedAtLocalDate: createdDate,
      foodPlanCreatedDate: createdDate,
      clientTimezone: resolveClientTimezone(),
      startDate: startDate || todayDateKey(),
      durationDays: PROGRAM_DURATION_DAYS,
      status: 'active',
      label: label || 'The HARDKOR Diet — 8-Week Program',
    },
    intake: {
      ...intake,
      defaultWakeTime: intake.wakeTime || '06:00',
    },
    plan: {
      servings: plan.servings,
      summary: {
        maintainTotalCals: plan.maintainTotalCals,
        reduceTotalCals: plan.reduceTotalCals,
        maintainProteinGrams: plan.maintainProteinGrams,
        reduceFatGrams: plan.reduceFatGrams,
        maintainFatCalories: plan.maintainFatCalories,
        reduceFatCalories: plan.reduceFatCalories,
        weeklyFatLossPounds: plan.weeklyFatLossPounds,
      },
      formula: plan.formula,
    },
    schedule: {
      heartRates: heartRates(intake.age),
      activityTargets: {
        weightTrainingHoursPerWeek: intake.weightTrainingHours,
        cardioHoursPerWeek: intake.cardioHours,
        fatBurningHoursPerWeek: intake.fatBurningHours,
      },
    },
    reference: {
      engineVersion: '1.0.0',
      engineSource: 'burnEngine.js',
      foodsCatalogVersion: FOODS_CATALOG_VERSION,
      generatedBy: 'burn-engine-web',
      websiteUrl: 'https://hardkoracademy.com',
    },
    meta: {
      customerRef: null,
      purchaseRef: null,
      allowRegenerate: false,
      expiresAt: null,
      supersedesProgramId: null,
      ...meta,
    },
    signature: null,
  };
}

export function validateProgramPackage(pkg) {
  const errors = [];
  if (!pkg || typeof pkg !== 'object') {
    return { ok: false, errors: ['Package must be a JSON object.'] };
  }
  if (pkg.packageType !== 'burn-and-build-program') {
    errors.push('Invalid packageType.');
  }
  if (!pkg.schemaVersion?.startsWith('1.')) {
    errors.push(`Unsupported schemaVersion: ${pkg.schemaVersion}`);
  }
  if (!pkg.program?.id) errors.push('Missing program.id.');
  if (!pkg.program?.startDate || !/^\d{4}-\d{2}-\d{2}$/.test(pkg.program.startDate)) {
    errors.push('Invalid program.startDate (expected YYYY-MM-DD).');
  }
  if (pkg.program?.status !== 'active') {
    errors.push(`Program status is "${pkg.program?.status}" — only active programs are supported.`);
  }
  const s = pkg.plan?.servings;
  if (!s) {
    errors.push('Missing plan.servings.');
  } else {
    for (const key of ['protein', 'grainsStarches', 'vegetables', 'fruits', 'fatReduce', 'fatMaintain']) {
      if (typeof s[key] !== 'number' || s[key] < 0) errors.push(`Invalid plan.servings.${key}.`);
    }
  }
  if (!pkg.intake?.leanBodyMass || pkg.intake.leanBodyMass <= 0) {
    errors.push('Missing intake.leanBodyMass.');
  }
  if (pkg.meta?.expiresAt && new Date(pkg.meta.expiresAt) < new Date()) {
    errors.push('Program has expired.');
  }
  return { ok: errors.length === 0, errors };
}

export function localDateKey(from, timeZone) {
  if (from == null || from === '') {
    if (arguments.length === 0) from = new Date();
    else return null;
  }
  const s = typeof from === 'string' ? from.trim() : from;
  if (typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s)) return s;
  const d = from instanceof Date ? from : new Date(from);
  if (Number.isNaN(d.getTime())) {
    const m = String(from).match(/^(\d{4})-(\d{2})-(\d{2})/);
    return m ? `${m[1]}-${m[2]}-${m[3]}` : null;
  }
  if (timeZone) {
    const parts = new Intl.DateTimeFormat('en-US', {
      timeZone,
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    }).formatToParts(d);
    const get = (type) => parts.find((part) => part.type === type)?.value;
    const year = get('year');
    const month = get('month');
    const day = get('day');
    if (year && month && day) return `${year}-${month}-${day}`;
  }
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function resolveClientTimezone() {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || null;
  } catch {
    return null;
  }
}

function todayDateKey() {
  return localDateKey(new Date());
}
