using Persis.Framework.Core.Condition;
using Persis.Framework.Core.Excel;
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;

namespace Persis.ERP.ViewModels.Report
{
	public class TotalPerSaleInvoiceReportVM
	{

		/// <summary>
		/// 
		/// <summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "RowNumber", 1)]
		public int RowNumber { get; set; }
		//===================================

		/// <summary>
		/// شماره سند
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentNo", 2)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentNo")]
		public int DocumentNo { get; set; }
		//------------------------------------
		public int HeaderId { get; set; }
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
        /// توضیحات
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Description", 79)]
        [StringLength(maximumLength: 1000)]
        public string Description { get; set; }
        //===================================

        /// <summary>
        /// تاریخ تایید
        /// </summary>
        //===================================
        [ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "VerifiedDateDisplay")]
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
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TransactionTypeName", 6)]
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
        /// وزن
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceWeight", 9)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceWeight")]
		public decimal SaleInvoiceWeight { get; set; }
		//===================================

		/// <summary>
		/// حجم
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceVolume", 10)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceVolume")]
		public decimal SaleInvoiceVolume { get; set; }
		//===================================

		/// <summary>
		/// وزن
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnWeight", 11)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnWeight")]
		public decimal SaleReturnWeight { get; set; }
		//===================================

		/// <summary>
		/// حجم
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnVolume", 12)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleReturnVolume")]
		public decimal SaleReturnVolume { get; set; }
		//===================================

		/// <summary>
		/// قیمت کل
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValue", 13)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValue")]
		public decimal GrossValue { get; set; }
		//===================================

		/// <summary>
		/// مبلغ تخفیف
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DiscountValue", 14)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DiscountValue")]
		public decimal DiscountValue { get; set; }
		//===================================

		/// <summary>
		/// مبلغ جایزه
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromotionValue", 15)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromotionValue")]
		public decimal PromotionValue { get; set; }
		//===================================

		/// <summary>
		//مبلغ ناخالص پس از کسر تخفیفات
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValueAfterDiscountsValue", 16)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GrossValueAfterDiscountsValue")]
		public decimal? GrossValueAfterDiscountsValue { get; set; }
		//===================================

		/// <summary>
		/// مالیات
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxValue", 17)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxValue")]
		public decimal TaxValue { get; set; }
		//===================================

		/// <summary>
		/// عوارض
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DutyValue", 18)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DutyValue")]
		public decimal DutyValue { get; set; }
		//==================================

		/// <summary>
		/// مالیات
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxAndDutyValue", 19)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxAndDutyValue")]
		public decimal TaxAndDutyValue { get; set; }
		//===================================

		/// <summary>
		/// قابل پرداخت
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NetValue", 20)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NetValue")]
		public decimal NetValue { get; set; }
		//===================================

		/// <summary>
		/// جمع تخفیف نقدی
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TotalCashPaymentDiscountValue", 21)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TotalCashPaymentDiscountValue")]
		public decimal TotalCashPaymentDiscountValue { get; set; }
		//===================================

		/// <summary>
		/// عامل اصلاح
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumOfModificationFactors", 22)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumOfModificationFactors")]
		public decimal? SumOfModificationFactors { get; set; }
		//==================================

		/// <summary>
		/// انبار
		/// </summary>
		//===================================
		public int WarehouseId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "WarehouseName", 23)]
		public string WarehouseName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "WarehouseCode", 24)]
		public long? WarehouseCode { get; set; }
		//===================================

		/// <summary>
		/// مسیر ویزیت
		/// </summary>
		//===================================
		public int? MarketingRouteId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketingRouteName", 25)]
		public string MarketingRouteName { get; set; }
		//-----------------------------------
		//[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketingRouteCode", 26)]
		public long? MarketingRouteCode { get; set; }
		//===================================

		/// <summary>
		/// لاین
		/// </summary>
		//===================================
		public int LineId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "LineName", 27)]
		public string LineName { get; set; }
		//-----------------------------------
		//[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "LineCode", 28)]
		public long? LineCode { get; set; }
		//-----------------------------------
		public List<int> LineProductIds { get; set; }
		//===================================

		/// <summary>
		/// بازاریاب
		/// </summary>
		//===================================
		public int MarketerId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketerName", 29)]
		public string MarketerName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MarketerCode", 30)]
		public long? MarketerCode { get; set; }
		//===================================

		/// <summary>
		/// سرپرست بازاریاب
		/// </summary>
		//===================================
		public int? AttendantId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AttendantName", 31)]
		public string AttendantName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AttendantCode", 32)]
		public long? AttendantCode { get; set; }
		//===================================

		/// <summary>
		/// سوپروایزر
		/// </summary>
		//===================================
		public int? SupervisorId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SupervisorName", 33)]
		public string SupervisorName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SupervisorCode", 34)]
		public long? SupervisorCode { get; set; }
		//===================================

		/// <summary>
		/// مدیر فروش
		/// </summary>
		//===================================
		public int? SaleManagerId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleManagerName", 35)]
		public string SaleManagerName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleManagerCode", 36)]
		public long? SaleManagerCode { get; set; }
		//===================================

		/// <summary>
		/// معاونت فروش
		/// </summary>
		//===================================
		public int? AssistanceId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AssistanceName", 37)]
		public string AssistanceName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "AssistanceCode", 38)]
		public long? AssistanceCode { get; set; }
		//===================================

		/// <summary>
		/// مشتری
		/// </summary>
		//===================================
		public int CustomerId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerName", 39)]
		public string CustomerName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerCode", 40)]
		public long? CustomerCode { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "IndividualTypeName", 41)]
		public string IndividualTypeName { get; set; }
		//===================================

		/// <summary>
		/// مشتری
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CityName", 42)]
		public string CityName { get; set; }
		//----------------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PostalCode", 43)]
		public string PostalCode { get; set; }
		//---------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "District", 44)]
		public string DistrictName { get; set; }
		//===================================

		/// <summary>
		/// آدرس مشتری
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerAddress", 45)]
		public string CustomerAddress { get; set; }
		//===================================

		/// <summary>
		/// تلفن مشتری
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PhoneNumber", 46)]
		public string PhoneNumber { get; set; }
		//----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "MobileNumber", 47)]
		public string MobileNumber { get; set; }
		//===================================

		/// <summary>
		/// کد ملی
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NationalIdNumber", 48)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "NationalIdNumber")]
		public string NationalIdNumber { get; set; }
		//===================================

		/// <summary>
		/// کد اقتصادی
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "FinancialIdNumber", 49)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "FinancialIdNumber")]
		public string FinancialIdNumber { get; set; }
		//===================================

		/// <summary>
		/// گروه کالا
		/// </summary>
		//===================================
		public int ProductCategoryId { get; set; }
		//----------------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductCategoryName", 50)]
		public string ProductCategoryName { get; set; }
		//----------------------------------------
		//[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ProductCategoryCode", 51)]
		public long? ProductCategoryCode { get; set; }
		//===================================

		/// <summary>
		/// بارکد 
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "BarCode", 52)]
		public string BarCode { get; set; }
		//=================================

		/// <summary>
		/// نوع فروش
		/// </summary>
		//===================================
		public int SaleTypeId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleTypeName", 53)]
		public string SaleTypeName { get; set; }
		//===================================

		/// <summary>
		///  نوع صنف
		/// </summary>
		//===================================
		public int GuildTypeId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GuildTypeName", 54)]
		public string GuildTypeName { get; set; }
		//-----------------------------------
		//[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "GuildTypeCode", 55)]
		public long? GuildTypeCode { get; set; }
		//===================================

		/// <summary>
		///  نوع صنف
		/// </summary>
		//===================================
		public int CustomerClassId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerClassName", 56)]
		public string CustomerClassName { get; set; }
		//-----------------------------------
		//[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CustomerClassCode", 57)]
		public long? CustomerClassCode { get; set; }
		//------------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "Tableau", 58)]
		public string Tableau { get; set; }
		//==================================

		/// <summary>
		///  راننده 
		/// </summary>
		//===================================
		public int DriverId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DriverName", 59)]
		public string DriverName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DriverCode", 60)]
		public long? DriverCode { get; set; }
		//===================================

		/// <summary>
		///  مامور پخش 
		/// </summary>
		//===================================
		public int? DeliveryManId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryManName", 61)]
		public string DeliveryManName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryManName", 62)]
		public long? DeliveryManCode { get; set; }
		//===================================

		/// <summary>
		///  مامورپخش کمکی 
		/// </summary>
		//===================================
		public int? CoDeliveryManId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CoDeliveryManName", 63)]
		public string CoDeliveryManName { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "CoDeliveryManCode", 64)]
		public long? CoDeliveryManCode { get; set; }
		//===================================

		/// <summary>
		///مبلغ نقدی 
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumCash", 65)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumCash")]
		public decimal? SumCash { get; set; }
		//===================================

		/// <summary>
		/// مبلغ حواله بانکی  
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumBankReceipt", 66)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumBankReceipt")]
		public decimal? SumBankReceipt { get; set; }
		//===================================

		/// <summary>
		/// مبلغ چک  
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumCheque", 67)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SumCheque")]
		public decimal? SumCheque { get; set; }
		//===================================

		/// <summary>
		/// مانده  
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceRemaindValue", 68)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleInvoiceRemaindValue")]
		public decimal? SaleInvoiceRemaindValue { get; set; }
		//===================================

		/// <summary>
		/// رسید توسط مشتری
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromissoryNoteSigned", 69)]
		[ConditionColumn(typeof(RESXs.Models.Report.TotalSaleReport), "PromissoryNoteSigned")]
		public bool PromissoryNoteSigned { get; set; }
		//===================================

		/// <summary>
		/// وضعیت سند
		/// </summary>
		//===================================
		public int DocumentStatusId { get; set; }
		//-----------------------------------
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DocumentStatusName", 70)]
		public string DocumentStatusName { get; set; }
		//-----------------------------------
		public long? DocumentStatusCode { get; set; }
		//===================================

		/// <summary>
		/// وضعیت تحویل به مشتری
		/// </summary>
		//===================================
		[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "DeliveryConfirmationDocumentStatusName", 71)]
		public string DeliveryConfirmationDocumentStatusName { get; set; }
		//-----------------------------------
		public long? DeliveryConfirmationDocumentStatusCode { get; set; }
        //===================================


        /// <summary>
        /// ارسال شده
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "IsExported", 72)]
        public bool IsExported { get; set; }
        //===================================

        /// <summary>
        /// تاریخ ارسال
        /// </summary>
        //===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ExportDate", 73)]

        public string ExportDateDisplay { get; set; }
        //-----------------------------------
        public DateTime? ExportDate { get; set; }
        //===================================

        /// <summary>
        /// شماره منحصر به فرد مالیاتی
        /// </summary>
		//===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "TaxUniqueCode", 74)]
        [StringLength(maximumLength: 23)]
        public string TaxUniqueCode { get; set; }
        //===================================

        /// <summary>
        /// شماره منحصر به فرد مالیاتی صورتحساب مرجع
        /// </summary>
		//===================================
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ReferenceTaxUniqueCode", 75)]
        [StringLength(maximumLength: 23)]
        public string ReferenceTaxUniqueCode { get; set; }
        //===================================

        /// <summary>
        /// نوع سامانه
        /// </summary>
		//===================================
        public int? ExportTargetTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "ExportTargetTypeName", 76)]
        public string ExportTargetTypeName { get; set; }
        //===================================

        /// <summary>
        /// موضوع صورتحساب
        /// </summary>
		//===================================
        public int? InvoiceActionTypeId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "InvoiceActionTypeName", 77)]
        public string InvoiceActionTypeName { get; set; }
        //===================================

        /// <summary>
        /// کانال فروش
        /// </summary>
        //===================================
        public int? SaleChannelId { get; set; }
        //-----------------------------------
        [ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SaleChannelName", 78)]
        public string SaleChannelName { get; set; }
        //-----------------------------------
        public long? SaleChannelCode { get; set; }
        //===================================

        /// <summary>
        /// نحوه پرداخت
        /// </summary>
        //===================================
        public int SettlementTypeId { get; set; }
		//-----------------------------------
		//[ExcelColumn(typeof(RESXs.Models.Report.TotalSaleReport), "SettlementTypeName", 72)]
		public string SettlementTypeName { get; set; }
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
	}
}
