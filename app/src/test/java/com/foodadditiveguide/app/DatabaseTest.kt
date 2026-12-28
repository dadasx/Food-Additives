package com.foodadditiveguide.app

import android.content.Context
import android.database.sqlite.SQLiteConstraintException
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.data.*
import kotlinx.coroutines.runBlocking
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.SQLiteMode

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@SQLiteMode(SQLiteMode.Mode.NATIVE)
class DatabaseTest {
    private val context get() = ApplicationProvider.getApplicationContext<Context>()
    private val room by lazy { Room.inMemoryDatabaseBuilder(context, CatalogDatabase::class.java).allowMainThreadQueries().build() }
    private val db get() = room.openHelper.writableDatabase
    @After fun close() = room.close()

    @Test fun foreignKeysAndNulls() = runBlocking {
        db.execSQL("INSERT INTO source(id,authority,jurisdiction,title,url,retrieved_at,language,document_kind,status) VALUES(1,'TEST','TEST','TEST','',1,'TEST','TEST','TEST')")
        val insert = "INSERT INTO additive(id,stable_id,name_zh,normalized_name,kind,review_status,is_active,primary_source_id) VALUES(1,'TEST','TEST','test','unknown','reviewed',1,?)"
        assertThrows(SQLiteConstraintException::class.java) { db.execSQL(insert, arrayOf(2)) }
        db.execSQL(insert, arrayOf(1))
        repeat(2) {
            db.execSQL("""INSERT INTO regulatory_rule(additive_id,jurisdiction,status,food_category_text,
                limit_type,raw_text,source_id,source_record_key,locator,reviewed_at)
                VALUES(1,'TEST','unknown','TEST','not_stated','TEST',1,?,'TEST',1)""", arrayOf(it))
        }
        val repo = CatalogRepository(room.catalog())
        val detail = repo.getDetail("TEST")!!
        assertNull(detail.additive.nameEn)
        assertEquals(2, detail.rules.size)
        assertNull(detail.rules.first().maxValueDecimal)
        assertEquals("TEST", repo.getSource(detail.rules.last().sourceId)?.title)
        assertFalse(db.query("PRAGMA foreign_key_check").use { it.moveToFirst() })
    }
    @Test fun exactDecimal() {
        val v = "123456789.1234567890"
        assertEquals(v, DecimalConverters().text(DecimalConverters().decimal(v)))
    }
}
