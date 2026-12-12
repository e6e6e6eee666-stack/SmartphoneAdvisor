from pathlib import Path
import os

root = Path(os.environ["ANDROID_PROJECT_DIR"])

def replace_once(path, old, new):
    file = root / path
    text = file.read_text(encoding="utf-8")
    count = text.count(old)
    if count == 0:
        if new in text:
            return
        raise SystemExit(f"Patch target in {path} is neither original nor already patched")
    if count != 1:
        raise SystemExit(f"Expected one patch target in {path}; found {count}")
    file.write_text(text.replace(old, new), encoding="utf-8")

dao_path = "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"
dao_text = (root / dao_path).read_text(encoding="utf-8")
if "backfillRecommendationAttributes" not in dao_text:
    anchor = '''    @Query("SELECT id FROM product_listing WHERE salesVariantId = :salesVariantId AND retailerId = :retailerId LIMIT 1")
'''
    methods = '''    @Query("""
        UPDATE recommendation_attributes SET
            gamingLevel = CASE WHEN :gamingLevel = 'UNKNOWN' THEN gamingLevel ELSE :gamingLevel END,
            cameraLevel = CASE WHEN :cameraLevel = 'UNKNOWN' THEN cameraLevel ELSE :cameraLevel END,
            batterySuitability = CASE WHEN :batterySuitability = 'UNKNOWN' THEN batterySuitability ELSE :batterySuitability END,
            generalLevel = CASE WHEN :generalLevel = 'UNKNOWN' THEN generalLevel ELSE :generalLevel END,
            workStudyLevel = CASE WHEN :workStudyLevel = 'UNKNOWN' THEN workStudyLevel ELSE :workStudyLevel END,
            videoLevel = CASE WHEN :videoLevel = 'UNKNOWN' THEN videoLevel ELSE :videoLevel END,
            aiLevel = CASE WHEN :aiLevel = 'UNKNOWN' THEN aiLevel ELSE :aiLevel END,
            osaifuKeitai = CASE WHEN :osaifuKeitai = 'UNKNOWN' THEN osaifuKeitai ELSE :osaifuKeitai END,
            waterproof = CASE WHEN :waterproof = 'UNKNOWN' THEN waterproof ELSE :waterproof END,
            esim = CASE WHEN :esim = 'UNKNOWN' THEN esim ELSE :esim END,
            fingerprint = CASE WHEN :fingerprint = 'UNKNOWN' THEN fingerprint ELSE :fingerprint END,
            wirelessCharging = CASE WHEN :wirelessCharging = 'UNKNOWN' THEN wirelessCharging ELSE :wirelessCharging END,
            microSd = CASE WHEN :microSd = 'UNKNOWN' THEN microSd ELSE :microSd END,
            headphoneJack = CASE WHEN :headphoneJack = 'UNKNOWN' THEN headphoneJack ELSE :headphoneJack END
        WHERE deviceVariantId = :deviceVariantId
    """)
    suspend fun backfillRecommendationAttributes(
        deviceVariantId: Long, gamingLevel: AttributeLevel, cameraLevel: AttributeLevel,
        batterySuitability: AttributeLevel, generalLevel: AttributeLevel, workStudyLevel: AttributeLevel,
        videoLevel: AttributeLevel, aiLevel: AttributeLevel, osaifuKeitai: SupportStatus,
        waterproof: SupportStatus, esim: SupportStatus, fingerprint: SupportStatus,
        wirelessCharging: SupportStatus, microSd: SupportStatus, headphoneJack: SupportStatus
    ): Int

    @Query("UPDATE physical_specs SET heightMm = COALESCE(:heightMm, heightMm), widthMm = COALESCE(:widthMm, widthMm), thicknessMm = COALESCE(:thicknessMm, thicknessMm), weightG = COALESCE(:weightG, weightG), measurementSource = COALESCE(:source, measurementSource) WHERE deviceVariantId = :deviceVariantId")
    suspend fun backfillPhysicalSpecs(deviceVariantId: Long, heightMm: Double?, widthMm: Double?, thicknessMm: Double?, weightG: Double?, source: String?): Int

    @Query("UPDATE display_specs SET diagonalInch = COALESCE(:diagonalInch, diagonalInch), resolutionText = COALESCE(:resolutionText, resolutionText), panelType = COALESCE(:panelType, panelType), refreshRateHz = COALESCE(:refreshRateHz, refreshRateHz), measurementSource = COALESCE(:source, measurementSource) WHERE deviceVariantId = :deviceVariantId")
    suspend fun backfillDisplaySpecs(deviceVariantId: Long, diagonalInch: Double?, resolutionText: String?, panelType: String?, refreshRateHz: Int?, source: String?): Int

    @Query("UPDATE camera_specs SET rearMainMp = COALESCE(:rearMainMp, rearMainMp), rearUltraWideMp = COALESCE(:rearUltraWideMp, rearUltraWideMp), rearTelephotoMp = COALESCE(:rearTelephotoMp, rearTelephotoMp), frontMp = COALESCE(:frontMp, frontMp), videoMaxText = COALESCE(:videoMaxText, videoMaxText), stabilizationText = COALESCE(:stabilizationText, stabilizationText), sourceNote = COALESCE(:source, sourceNote) WHERE deviceVariantId = :deviceVariantId")
    suspend fun backfillCameraSpecs(deviceVariantId: Long, rearMainMp: Double?, rearUltraWideMp: Double?, rearTelephotoMp: Double?, frontMp: Double?, videoMaxText: String?, stabilizationText: String?, source: String?): Int

    @Query("UPDATE battery_specs SET capacityMah = COALESCE(:capacityMah, capacityMah), chargingPowerW = COALESCE(:chargingPowerW, chargingPowerW), wirelessCharging = CASE WHEN :wirelessCharging = 'UNKNOWN' THEN wirelessCharging ELSE :wirelessCharging END, manufacturerClaim = COALESCE(:manufacturerClaim, manufacturerClaim), sourceNote = COALESCE(:source, sourceNote) WHERE deviceVariantId = :deviceVariantId")
    suspend fun backfillBatterySpecs(deviceVariantId: Long, capacityMah: Int?, chargingPowerW: Int?, wirelessCharging: SupportStatus, manufacturerClaim: String?, source: String?): Int

    @Query("UPDATE connectivity_specs SET fiveG = CASE WHEN :fiveG = 'UNKNOWN' THEN fiveG ELSE :fiveG END, simCount = COALESCE(:simCount, simCount), esim = CASE WHEN :esim = 'UNKNOWN' THEN esim ELSE :esim END, wifiText = COALESCE(:wifiText, wifiText), bluetoothText = COALESCE(:bluetoothText, bluetoothText), sourceNote = COALESCE(:source, sourceNote) WHERE deviceVariantId = :deviceVariantId")
    suspend fun backfillConnectivitySpecs(deviceVariantId: Long, fiveG: SupportStatus, simCount: Int?, esim: SupportStatus, wifiText: String?, bluetoothText: String?, source: String?): Int

    @Query("UPDATE software_specs SET osVersion = COALESCE(:osVersion, osVersion), updateSupportYears = COALESCE(:updateSupportYears, updateSupportYears), securitySupportUntil = COALESCE(:securitySupportUntil, securitySupportUntil), sourceNote = COALESCE(:source, sourceNote) WHERE deviceVariantId = :deviceVariantId")
    suspend fun backfillSoftwareSpecs(deviceVariantId: Long, osVersion: String?, updateSupportYears: Int?, securitySupportUntil: String?, source: String?): Int

'''
    if anchor not in dao_text:
        raise SystemExit("PhoneDao insertion anchor not found")
    (root / dao_path).write_text(dao_text.replace(anchor, methods + anchor), encoding="utf-8")

old_block = '''            record.variants.forEach { variant ->
                if (db.phoneDao().getDeviceVariantIdByModelIdStorageAndRam(modelId, variant.storageGb, variant.ramGb) != null) return@forEach
                val variantId = db.phoneDao().insertVariants(listOf(DeviceVariantEntity(modelId = modelId, storageGb = variant.storageGb, ramGb = variant.ramGb))).single()
                db.phoneDao().insertAttributes(listOf(RecommendationAttributesEntity(
                    deviceVariantId = variantId,
                    gamingLevel = record.gaming,
                    cameraLevel = record.camera,
                    batterySuitability = record.battery,
                    generalLevel = record.general,
                    workStudyLevel = record.work,
                    videoLevel = record.video,
                    aiLevel = record.ai,
                    osaifuKeitai = record.osaifu,
                    waterproof = record.waterproof,
                    esim = record.esim,
                    fingerprint = record.fingerprint,
                    wirelessCharging = record.wireless,
                    microSd = record.microSd,
                    headphoneJack = record.headphone
                )))
                db.phoneDao().insertPrices(listOf(PriceRecordEntity(
                    deviceVariantId = variantId,
                    priceType = "NORMAL",
                    priceYen = null,
                    checkedAt = System.currentTimeMillis(),
                    isCurrent = true
                )))
                record.physical?.let { p -> db.phoneDao().insertPhysicalSpecs(listOf(PhysicalSpecsEntity(0, variantId, p.h, p.w, p.t, p.weight, p.source))) }
                    ?: db.phoneDao().insertPhysicalSpecs(listOf(PhysicalSpecsEntity(deviceVariantId = variantId)))
                record.display?.let { p -> db.phoneDao().insertDisplaySpecs(listOf(DisplaySpecsEntity(0, variantId, null, null, p.diagonal, p.resolution, p.panel, p.refresh, p.source))) }
                    ?: db.phoneDao().insertDisplaySpecs(listOf(DisplaySpecsEntity(deviceVariantId = variantId)))
                record.cameraSpecs?.let { p -> db.phoneDao().insertCameraSpecs(listOf(CameraSpecsEntity(0, variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source))) }
                    ?: db.phoneDao().insertCameraSpecs(listOf(CameraSpecsEntity(deviceVariantId = variantId)))
                record.batterySpecs?.let { p -> db.phoneDao().insertBatterySpecs(listOf(BatterySpecsEntity(0, variantId, p.mah, p.chargingW, p.wireless, p.claim, null, p.source))) }
                    ?: db.phoneDao().insertBatterySpecs(listOf(BatterySpecsEntity(deviceVariantId = variantId)))
                record.connectivity?.let { p -> db.phoneDao().insertConnectivitySpecs(listOf(ConnectivitySpecsEntity(0, variantId, p.fiveG, p.simCount, p.esim, p.wifi, p.bluetooth, p.source))) }
                    ?: db.phoneDao().insertConnectivitySpecs(listOf(ConnectivitySpecsEntity(deviceVariantId = variantId)))
                record.software?.let { p -> db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(0, variantId, p.os, p.years, p.security, p.source))) }
                    ?: db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(deviceVariantId = variantId)))
            }'''
new_block = '''            record.variants.forEach { variant ->
                val existingVariantId = db.phoneDao().getDeviceVariantIdByModelIdStorageAndRam(modelId, variant.storageGb, variant.ramGb)
                val variantId = existingVariantId ?: db.phoneDao().insertVariants(listOf(
                    DeviceVariantEntity(modelId = modelId, storageGb = variant.storageGb, ramGb = variant.ramGb)
                )).single()

                db.phoneDao().insertAttributes(listOf(RecommendationAttributesEntity(
                    deviceVariantId = variantId,
                    gamingLevel = record.gaming,
                    cameraLevel = record.camera,
                    batterySuitability = record.battery,
                    generalLevel = record.general,
                    workStudyLevel = record.work,
                    videoLevel = record.video,
                    aiLevel = record.ai,
                    osaifuKeitai = record.osaifu,
                    waterproof = record.waterproof,
                    esim = record.esim,
                    fingerprint = record.fingerprint,
                    wirelessCharging = record.wireless,
                    microSd = record.microSd,
                    headphoneJack = record.headphone
                )))
                if (existingVariantId == null) {
                    db.phoneDao().insertPrices(listOf(PriceRecordEntity(
                        deviceVariantId = variantId,
                        priceType = "NORMAL",
                        priceYen = null,
                        checkedAt = System.currentTimeMillis(),
                        isCurrent = true
                    )))
                }

                record.physical?.let { p -> db.phoneDao().insertPhysicalSpecs(listOf(PhysicalSpecsEntity(0, variantId, p.h, p.w, p.t, p.weight, p.source))) }
                    ?: db.phoneDao().insertPhysicalSpecs(listOf(PhysicalSpecsEntity(deviceVariantId = variantId)))
                record.display?.let { p -> db.phoneDao().insertDisplaySpecs(listOf(DisplaySpecsEntity(0, variantId, null, null, p.diagonal, p.resolution, p.panel, p.refresh, p.source))) }
                    ?: db.phoneDao().insertDisplaySpecs(listOf(DisplaySpecsEntity(deviceVariantId = variantId)))
                record.cameraSpecs?.let { p -> db.phoneDao().insertCameraSpecs(listOf(CameraSpecsEntity(0, variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source))) }
                    ?: db.phoneDao().insertCameraSpecs(listOf(CameraSpecsEntity(deviceVariantId = variantId)))
                record.batterySpecs?.let { p -> db.phoneDao().insertBatterySpecs(listOf(BatterySpecsEntity(0, variantId, p.mah, p.chargingW, p.wireless, p.claim, null, p.source))) }
                    ?: db.phoneDao().insertBatterySpecs(listOf(BatterySpecsEntity(deviceVariantId = variantId)))
                record.connectivity?.let { p -> db.phoneDao().insertConnectivitySpecs(listOf(ConnectivitySpecsEntity(0, variantId, p.fiveG, p.simCount, p.esim, p.wifi, p.bluetooth, p.source))) }
                    ?: db.phoneDao().insertConnectivitySpecs(listOf(ConnectivitySpecsEntity(deviceVariantId = variantId)))
                record.software?.let { p -> db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(0, variantId, p.os, p.years, p.security, p.source))) }
                    ?: db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(deviceVariantId = variantId)))

                db.phoneDao().backfillRecommendationAttributes(
                    variantId, record.gaming, record.camera, record.battery, record.general, record.work,
                    record.video, record.ai, record.osaifu, record.waterproof, record.esim,
                    record.fingerprint, record.wireless, record.microSd, record.headphone
                )
                record.physical?.let { p -> db.phoneDao().backfillPhysicalSpecs(variantId, p.h, p.w, p.t, p.weight, p.source) }
                record.display?.let { p -> db.phoneDao().backfillDisplaySpecs(variantId, p.diagonal, p.resolution, p.panel, p.refresh, p.source) }
                record.cameraSpecs?.let { p -> db.phoneDao().backfillCameraSpecs(variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source) }
                record.batterySpecs?.let { p -> db.phoneDao().backfillBatterySpecs(variantId, p.mah, p.chargingW, p.wireless, p.claim, p.source) }
                record.connectivity?.let { p -> db.phoneDao().backfillConnectivitySpecs(variantId, p.fiveG, p.simCount, p.esim, p.wifi, p.bluetooth, p.source) }
                record.software?.let { p -> db.phoneDao().backfillSoftwareSpecs(variantId, p.os, p.years, p.security, p.source) }
            }'''
replace_once("app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt", old_block, new_block)

test_content = r'''package jp.smartphoneadvisor.app.data

import androidx.room.Room
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class CatalogExpansionBackfillRuntimeTest {
    @Test fun existingArrowsAlpha2VariantReceivesUpdatedOfficialSpecsWithoutDuplicatePrices() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java)
            .allowMainThreadQueries()
            .build()
        try {
            CatalogExpansion.ensureExpanded(database)
            val before = database.openHelper.readableDatabase.query(
                "SELECT COUNT(*) FROM price_record WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)"
            )
            val initialPriceRows = before.use { assertTrue(it.moveToFirst()); it.getInt(0) }

            database.openHelper.writableDatabase.execSQL("UPDATE physical_specs SET heightMm = 150.0, widthMm = 70.0, thicknessMm = 8.0, weightG = 180.0 WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)")
            database.openHelper.writableDatabase.execSQL("UPDATE display_specs SET diagonalInch = NULL, resolutionText = NULL, panelType = NULL, refreshRateHz = NULL WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)")
            database.openHelper.writableDatabase.execSQL("UPDATE battery_specs SET capacityMah = 5000, chargingPowerW = NULL WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)")
            database.openHelper.writableDatabase.execSQL("UPDATE connectivity_specs SET esim = 'UNKNOWN', wifiText = NULL, bluetoothText = NULL WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)")
            database.openHelper.writableDatabase.execSQL("UPDATE recommendation_attributes SET osaifuKeitai = 'UNKNOWN', waterproof = 'UNKNOWN', esim = 'UNKNOWN', fingerprint = 'UNKNOWN', microSd = 'UNKNOWN', headphoneJack = 'UNKNOWN' WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)")

            CatalogExpansion.ensureExpanded(database)

            val specs = database.openHelper.readableDatabase.query(
                "SELECT p.heightMm, p.widthMm, p.thicknessMm, p.weightG, d.diagonalInch, d.resolutionText, d.panelType, d.refreshRateHz, b.capacityMah, b.chargingPowerW, c.esim, c.wifiText, c.bluetoothText, a.osaifuKeitai, a.waterproof, a.esim, a.fingerprint, a.microSd, a.headphoneJack FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId JOIN physical_specs p ON p.deviceVariantId = dv.id JOIN display_specs d ON d.deviceVariantId = dv.id JOIN battery_specs b ON b.deviceVariantId = dv.id JOIN connectivity_specs c ON c.deviceVariantId = dv.id JOIN recommendation_attributes a ON a.deviceVariantId = dv.id WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12"
            )
            specs.use {
                assertTrue(it.moveToFirst())
                assertEquals(155.0, it.getDouble(0), 0.0)
                assertEquals(72.0, it.getDouble(1), 0.0)
                assertEquals(8.6, it.getDouble(2), 0.0)
                assertEquals(187.0, it.getDouble(3), 0.0)
                assertEquals(6.4, it.getDouble(4), 0.0)
                assertEquals("1200 x 2670", it.getString(5))
                assertEquals("LTPO OLED", it.getString(6))
                assertEquals(144, it.getInt(7))
                assertEquals(5370, it.getInt(8))
                assertEquals(90, it.getInt(9))
                assertEquals("SUPPORTED", it.getString(10))
                assertEquals("Wi-Fi 6E", it.getString(11))
                assertEquals("Bluetooth 5.4", it.getString(12))
                assertEquals("SUPPORTED", it.getString(13))
                assertEquals("SUPPORTED", it.getString(14))
                assertEquals("SUPPORTED", it.getString(15))
                assertEquals("SUPPORTED", it.getString(16))
                assertEquals("SUPPORTED", it.getString(17))
                assertEquals("NOT_SUPPORTED", it.getString(18))
            }

            val after = database.openHelper.readableDatabase.query(
                "SELECT COUNT(*) FROM price_record WHERE deviceVariantId = (SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'FCNT' AND m.modelName = 'arrows Alpha2' AND dv.storageGb = 512 AND dv.ramGb = 12 LIMIT 1)"
            )
            after.use { assertTrue(it.moveToFirst()); assertEquals(initialPriceRows, it.getInt(0)) }
        } finally {
            database.close()
        }
    }
}
'''
test_path = root / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
test_path.parent.mkdir(parents=True, exist_ok=True)
test_path.write_text(test_content, encoding="utf-8")
print("Applied CatalogExpansion repeat-import backfill and runtime regression test")
