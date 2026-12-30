using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using Persis.ERP.ViewModels.BaseViewModels;
using Persis.ERP.ViewModels.Models.Reports;
using Persis.Framework.Core.Condition;
using Persis.Framework.Core.Excel;

namespace Persis.ERP.ViewModels.Report
{
    public class TotalSaleReportVM : IHaveBaseUiURL
    {
        public string BaseUiUrl { get; set; }

        /// <summary>
        /// 
        /// <summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "RowNumber", 1)]
        public int RowNumber { get; set; }
        //===================================

        /// <summary>
        /// HeaderId
        /// <summary>
        //===================================
        public int HeaderId { get; set; }
        //-----------------------------------
        public int DetailId { get; set; }
        //===================================

        /// <summary>
        /// شماره سند
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentNo", 2)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentNo")]
        public int DocumentNo { get; set; }
        //==================================

        /// <summary>
        /// تاریخ 
        /// </summary>
        //===================================
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentDateDisplay")]
        public DateTime DocumentDate { get; set; }
        //------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentDateDisplay", 3)]
        public string DocumentDateDisplay { get; set; }
        //===================================

        /// <summary>
        /// تاریخ تایید
        /// </summary>
        //===================================
        public DateTime? VerifiedDate { get; set; }
        //------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "VerifiedDateDisplay", 4)]
        public string VerifiedDateDisplay { get; set; }
        //===================================

        /// <summary>
        /// مرجع فاکتور فروش
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SourceSaleInvoiceDocumentNo", 5)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SourceSaleInvoiceDocumentNo")]
        public int? SourceSaleInvoiceDocumentNo { get; set; }
        //===================================

        /// <summary>
        /// نوع فاکتور
        /// </summary>
        //===================================
        public int Type { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TransactionTypeName", 6)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TransactionTypeName")]
        public string TransactionTypeName { get; set; }
        //-----------------------------------
        public int TransactionTypeCode { get; set; }
        //===================================

        /// <summary>
        /// لیست پخش 
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryListDocumentNo", 7)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryListDocumentNo")]
        public int? DeliveryListDocumentNo { get; set; }
        //----------------------------------
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryListDocumentDateDisplay")]
        public DateTime? DeliveryListDocumentDate { get; set; }
        //------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryListDocumentDateDisplay", 8)]
        public string DeliveryListDocumentDateDisplay { get; set; }
        //===================================

        /// <summary>
        /// سال مالی
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AccountingPeriodName", 8)]
        public string AccountingPeriodName { get; set; }
        //===================================

        /// <summary>
        ///  کالا
        /// </summary>
        //===================================
        public int ProductId { get; set; }
        //----------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductCode", 9)]
        public long? ProductCode { get; set; }
        //----------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "BrandName", 10)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "BrandName")]
        public string BrandName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductName", 11)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductName")]
        public string ProductName { get; set; }
        //----------------------------------------
        public long ProductMUTypeCode { get; set; }
        //===================================

        /// <summary>
        /// تعداد کل
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MajorMU", 12)]
        public int MajorMU { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductMajorMUName", 13)]
        public string ProductMajorMUName { get; set; }
        //===================================

        /// <summary>
        /// واحد کالا
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MainMU", 14)]
        public int MainMU { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductMainMUName", 15)]
        public string ProductMainMUName { get; set; }
        //===================================

        /// <summary>
        /// تعداد مبنا
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MinorMU", 16)]
        public int MinorMU { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductMinorMUName", 17)]
        public string ProductMinorMUName { get; set; }
        //===================================

        /// <summary>
        ///وزن خالص
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceNetWeight", 18)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceNetWeight")]
        public decimal SaleInvoiceNetWeight { get; set; }
        //===================================

        /// <summary>
        /// وزن
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceWeight", 19)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceWeight")]
        public decimal SaleInvoiceWeight { get; set; }
        //===================================

        /// <summary>
        /// حجم
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceVolume", 20)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceVolume")]
        public decimal SaleInvoiceVolume { get; set; }
        //===================================

        /// <summary>
        ///وزن خالص
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnNetWeight", 21)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnNetWeight")]
        public decimal SaleReturnNetWeight { get; set; }
        //===================================

        /// <summary>
        /// وزن
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnWeight", 22)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnWeight")]
        public decimal SaleReturnWeight { get; set; }
        //===================================

        /// <summary>
        /// حجم
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnVolume", 23)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnVolume")]
        public decimal SaleReturnVolume { get; set; }
        //===================================

        /// <summary>
        ///قیمت مصرف کننده 
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "EndUserFee", 25)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "EndUserFee")]
        public decimal EndUserFee { get; set; }
        //===================================

        /// <summary>
        /// تاریخ تولید
        /// </summary>
        //===================================
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MfgDate")]
        public DateTime MfgDate { get; set; }
        //-----------------------------------
        //[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MfgDate", 26)]
        public string MfgDateDisplay { get; set; }
        //===================================

        /// <summary>
        /// تاریخ انقضاء
        /// </summary>
        //===================================
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ExpDate")]
        public DateTime ExpDate { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ExpDate", 27)]
        public string ExpDateDisplay { get; set; }
        //===================================

        /// <summary>
        /// تعداد کل
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TotalAmount", 24)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TotalAmount")]
        public int TotalAmount { get; set; }
        //===================================

        /// <summary>
        /// قیمت واحد
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Fee", 29)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Fee")]
        public decimal Fee { get; set; }
        //===================================

        /// <summary>
        /// قیمت کل
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValue", 30)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValue")]
        public decimal GrossValue { get; set; }
        //===================================

        /// <summary>
        /// درصد تخفیف
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DiscountRate", 31)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DiscountRate")]
        public decimal DiscountRate { get; set; }
        //===================================

        /// <summary>
        /// مبلغ تخفیف
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DiscountValue", 32)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DiscountValue")]
        public decimal DiscountValue { get; set; }
        //===================================

        /// <summary>
        /// درصد جایزه
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromotionRate", 33)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromotionRate")]
        public decimal PromotionRate { get; set; }
        //===================================

        /// <summary>
        /// مبلغ جایزه
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromotionValue", 34)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromotionValue")]
        public decimal PromotionValue { get; set; }
        //===================================

        /// <summary>
        //مبلغ ناخالص پس از کسر تخفیفات
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValueAfterDiscountsValue", 35)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValueAfterDiscountsValue")]
        public decimal? GrossValueAfterDiscountsValue { get; set; }
        //===================================

        /// <summary>
        /// مالیات
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxValue", 36)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxValue")]
        public decimal TaxValue { get; set; }
        //===================================

        /// <summary>
        /// عوارض
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DutyValue", 37)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DutyValue")]
        public decimal DutyValue { get; set; }
        //==================================

        /// <summary>
        /// مالیات
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxAndDutyValue", 38)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxAndDutyValue")]
        public decimal TaxAndDutyValue { get; set; }
        //===================================

        /// <summary>
        /// قابل پرداخت
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NetValue", 39)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NetValue")]
        public decimal NetValue { get; set; }
        //===================================

        /// <summary>
        /// عامل اصلاح
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumOfModificationFactors", 40)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumOfModificationFactors")]
        public decimal? SumOfModificationFactors { get; set; }
        //==================================

        /// <summary>
        /// انبار
        /// </summary>
        //===================================
        public int WarehouseId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "WarehouseName", 41)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "WarehouseName")]
        public string WarehouseName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "WarehouseCode", 42)]
        public long? WarehouseCode { get; set; }
        //===================================

        /// <summary>
        /// مسیر ویزیت
        /// </summary>
        //===================================
        public int? MarketingRouteId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketingRouteName", 43)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketingRouteName")]
        public string MarketingRouteName { get; set; }
        //-----------------------------------
        //[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketingRouteCode", 44)]
        public long? MarketingRouteCode { get; set; }
        //===================================

        /// <summary>
        /// لاین
        /// </summary>
        //===================================
        public int LineId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "LineName", 45)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "LineName")]
        public string LineName { get; set; }
        //-----------------------------------
        //[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "LineCode", 46)]
        public long? LineCode { get; set; }
        //-----------------------------------
        public List<int> LineProductIds { get; set; }
        //===================================

        /// <summary>
        /// تامین کننده
        /// </summary>
        //===================================
        public int? VendorId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "VendorName", 47)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "VendorName")]
        public string VendorName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "VendorCode", 48)]
        public long? VendorCode { get; set; }
        //===================================

        /// <summary>
        /// بازاریاب
        /// </summary>
        //===================================
        public int MarketerId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketerName", 49)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketerName")]
        public string MarketerName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketerCode", 50)]
        public long? MarketerCode { get; set; }
        //===================================

        /// <summary>
        /// سرپرست بازاریاب
        /// </summary>
        //===================================
        public int? AttendantId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AttendantName", 51)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AttendantName")]
        public string AttendantName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AttendantCode", 52)]
        public long? AttendantCode { get; set; }
        //===================================

        /// <summary>
        /// سوپروایزر
        /// </summary>
        //===================================
        public int? SupervisorId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SupervisorName", 53)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SupervisorName")]
        public string SupervisorName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SupervisorCode", 54)]
        public long? SupervisorCode { get; set; }
        //===================================

        /// <summary>
        /// مدیر فروش
        /// </summary>
        //===================================
        public int? SaleManagerId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleManagerName", 55)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleManagerName")]
        public string SaleManagerName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleManagerCode", 56)]
        public long? SaleManagerCode { get; set; }
        //===================================

        /// <summary>
        /// معاونت فروش
        /// </summary>
        //===================================
        public int? AssistanceId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AssistanceName", 57)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AssistanceName")]
        public string AssistanceName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AssistanceCode", 58)]
        public long? AssistanceCode { get; set; }
        //===================================

        /// <summary>
        /// مشتری
        /// </summary>
        //===================================
        public int CustomerId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerName", 59)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerName")]
        public string CustomerName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerCode", 60)]
        public long? CustomerCode { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "IndividualTypeName", 61)]
        public string IndividualTypeName { get; set; }
        //===================================

        /// <summary>
        /// مشتری
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CityName", 62)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CityName")]
        public string CityName { get; set; }
        //----------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PostalCode", 63)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PostalCode")]
        public string PostalCode { get; set; }
        //---------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "HubName", 64)]
        public string HubName { get; set; }
        //---------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "District", 65)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "District")]
        public string DistrictName { get; set; }
        //===================================

        /// <summary>
        /// آدرس مشتری
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerAddress", 66)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerAddress")]
        public string CustomerAddress { get; set; }
        //===================================

        /// <summary>
        /// تلفن مشتری
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PhoneNumber", 67)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PhoneNumber")]
        public string PhoneNumber { get; set; }
        //----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MobileNumber", 68)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MobileNumber")]
        public string MobileNumber { get; set; }
        //===================================

        /// <summary>
        /// کد ملی
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NationalIdNumber", 69)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NationalIdNumber")]
        public string NationalIdNumber { get; set; }
        //===================================

        /// <summary>
        /// کد اقتصادی
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "FinancialIdNumber", 70)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "FinancialIdNumber")]
        public string FinancialIdNumber { get; set; }
        //----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PersonEconomicCode", 71)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PersonEconomicCode")]
        public string PersonEconomicCode { get; set; }
        //===================================

        /// <summary>
        /// گروه کالا
        /// </summary>
        //===================================
        public int ProductCategoryId { get; set; }
        //----------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductCategoryName", 72)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductCategoryName")]
        public string ProductCategoryName { get; set; }
        //----------------------------------------
       //[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductCategoryCode", 73)]
        public long? ProductCategoryCode { get; set; }
        //===================================

        /// <summary>
        /// بارکد 
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "BarCode", 74)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "BarCode")]
        public string BarCode { get; set; }
        //=================================

        /// <summary>
        /// نوع فروش
        /// </summary>
        //===================================
        public int SaleTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleTypeName", 75)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleTypeName")]
        public string SaleTypeName { get; set; }
        //===================================

        /// <summary>
        ///  نوع صنف
        /// </summary>
        //===================================
        public int GuildTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GuildTypeName", 76)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GuildTypeName")]
        public string GuildTypeName { get; set; }
        //-----------------------------------
        //[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GuildTypeCode", 77)]
        public long? GuildTypeCode { get; set; }
        //===================================

        /// <summary>
        ///  نوع صنف
        /// </summary>
        //===================================
        public int CustomerClassId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerClassName", 78)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerClassName")]
        public string CustomerClassName { get; set; }
        //-----------------------------------
        //[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerClassCode", 79)]
        public long? CustomerClassCode { get; set; }
        //------------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Tableau", 80)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Tableau")]
        public string Tableau { get; set; }
        //===================================

        /// <summary>
        ///  راننده 
        /// </summary>
        //===================================
        public int DriverId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DriverName", 81)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DriverName")]
        public string DriverName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DriverCode", 82)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DriverCode")]
        public long? DriverCode { get; set; }
        //===================================

        /// <summary>
        ///  مامور پخش 
        /// </summary>
        //===================================
        public int? DeliveryManId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryManName", 83)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryManName")]
        public string DeliveryManName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryManCode", 84)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryManCode")]
        public long? DeliveryManCode { get; set; }
        //===================================

        /// <summary>
        ///  مامورپخش کمکی 
        /// </summary>
        //===================================
        public int? CoDeliveryManId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CoDeliveryManName", 85)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CoDeliveryManName")]
        public string CoDeliveryManName { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CoDeliveryManCode", 86)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CoDeliveryManCode")]
        public long? CoDeliveryManCode { get; set; }
        //===================================

        /// <summary>
        /// رسید توسط مشتری
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromissoryNoteSigned", 87)]
        public bool PromissoryNoteSigned { get; set; }
        //===================================

        /// <summary>
        /// وضعیت سند
        /// </summary>
        //===================================
        public int DocumentStatusId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentStatusName", 88)]
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentStatusName")]
        public string DocumentStatusName { get; set; }
        //-----------------------------------
        public long? DocumentStatusCode { get; set; }
        //===================================

        /// <summary>
        /// وضعیت تحویل به مشتری
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryConfirmationDocumentStatusName", 89)]
        public string DeliveryConfirmationDocumentStatusName { get; set; }
        //-----------------------------------
        public long? DeliveryConfirmationDocumentStatusCode { get; set; }
        //===================================

        /// <summary>
        /// نحوه پرداخت
        /// </summary>
        //===================================
        public int SettlementTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SettlementTypeName", 90)]
        public string SettlementTypeName { get; set; }
        //===================================

        /// <summary>
        /// تعداد بر اساس واحد ها
        /// </summary>
        //===================================
        public MeasurmentUnitViewModel Amount { get; set; } = new MeasurmentUnitViewModel();
        //===================================

        /// <summary>
        /// نسبت کل به مبنا
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MajorMainRatio", 91)]
        public int? MajorMainRatio { get; set; }
        //===================================

        /// <summary>
        /// نسبت مبنا به جزء
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MainMinorRatio", 92)]
        public int MainMinorRatio { get; set; }
        //==================================

        /// <summary>
        /// ارسال شده
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "IsExported", 93)]
        public bool IsExported { get; set; }
        //===================================

        /// <summary>
        /// تاریخ ارسال
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ExportDate", 94)]

        public string ExportDateDisplay { get; set; }
        //-----------------------------------
        public DateTime? ExportDate { get; set; }
        //===================================

        /// <summary>
        /// شماره منحصر به فرد مالیاتی
        /// </summary>
		//===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxUniqueCode", 95)]
        [StringLength(maximumLength: 23)]
        public string TaxUniqueCode { get; set; }
        //===================================

        /// <summary>
        /// شماره منحصر به فرد مالیاتی صورتحساب مرجع
        /// </summary>
		//===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ReferenceTaxUniqueCode", 96)]
        [StringLength(maximumLength: 23)]
        public string ReferenceTaxUniqueCode { get; set; }
        //===================================

        /// <summary>
        /// نوع سامانه
        /// </summary>
		//===================================
        public int? ExportTargetTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ExportTargetTypeName", 97)]
        public string ExportTargetTypeName { get; set; }
        //===================================

        /// <summary>
        /// موضوع صورتحساب
        /// </summary>
		//===================================
        public int? InvoiceActionTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "InvoiceActionTypeName", 98)]
        public string InvoiceActionTypeName { get; set; }
        //===================================

        /// <summary>
        /// 
        /// </summary>
        //===================================
        public string Value { get; set; }
        //===================================

        /// <summary>
        /// 
        /// </summary>
        //===================================
        public string ValueDisplay { get; set; }
        //===================================

        /// <summary>
        /// لینک اکسل
        /// </summary>
        //===================================
        public string HyperLink { get; set; }
        //==================================

        /// <summary>
        /// TotalCount
        /// </summary>
        //===================================
        public int TotalCount { get; set; }
        //=================================

        /// <summary>
        /// توضیحات
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Description", 99)]
        public string Description { get; set; }
        public decimal TotalCashPaymentDiscountValue { get; set; }
        public decimal Cash { get; set; }
        public decimal BankReceipt { get; set; }
        public decimal Cheque { get; set; }
        public decimal SaleInvoiceRemaindValue { get; set; }

        //===================================

        //------------------------------------------------------------------------------------------
        public Uri GetDocumentNoHiperLink()
        {
            return new Uri($"{this.BaseUiUrl}{this.HyperLink}");
        }
        //------------------------------------------------------------------------------------------
    }

    public class SumTotalSaleReportVM
    {
        public decimal SumOfMajorMU { get; set; }
        public decimal SumOfMainMU { get; set; }
        public decimal SumOfMinorMU { get; set; }
        public decimal SumOfSaleInvoiceNetWeight { get; set; }
        public decimal SumOfSaleInvoiceWeight { get; set; }
        public decimal SumOfSaleInvoiceVolume { get; set; }
        public decimal SumOfSaleReturnNetWeight { get; set; }
        public decimal SumOfSaleReturnWeight { get; set; }
        public decimal SumOfSaleReturnVolume { get; set; }
        public decimal SumOfTotalAmount { get; set; }
        public decimal SumOfGrossValue { get; set; }
        public decimal SumOfDiscountValue { get; set; }
        public decimal SumOfPromotionValue { get; set; }
        public decimal SumOfGrossValueAfterDiscountsValue { get; set; }
        public decimal SumOfTaxValue { get; set; }
        public decimal SumOfDutyValue { get; set; }
        public decimal SumOfTaxAndDutyValue { get; set; }
        public decimal SumOfNetValue { get; set; }
        public decimal SumOfTotalCashPaymentDiscountValue { get; set; }
        public decimal TotalSumOfModificationFactors { get; set; }
        public decimal SumOfCash { get; set; }
        public decimal SumOfBankReceipt { get; set; }
        public decimal SumOfCheque { get; set; }
        public decimal SumOfSaleInvoiceRemaindValue { get; set; }
    }
}
