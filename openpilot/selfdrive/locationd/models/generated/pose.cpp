#include "pose.h"

namespace {
#define DIM 18
#define EDIM 18
#define MEDIM 18
typedef void (*Hfun)(double *, double *, double *);
const static double MAHA_THRESH_4 = 7.814727903251177;
const static double MAHA_THRESH_10 = 7.814727903251177;
const static double MAHA_THRESH_13 = 7.814727903251177;
const static double MAHA_THRESH_14 = 7.814727903251177;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_6497612007031226454) {
   out_6497612007031226454[0] = delta_x[0] + nom_x[0];
   out_6497612007031226454[1] = delta_x[1] + nom_x[1];
   out_6497612007031226454[2] = delta_x[2] + nom_x[2];
   out_6497612007031226454[3] = delta_x[3] + nom_x[3];
   out_6497612007031226454[4] = delta_x[4] + nom_x[4];
   out_6497612007031226454[5] = delta_x[5] + nom_x[5];
   out_6497612007031226454[6] = delta_x[6] + nom_x[6];
   out_6497612007031226454[7] = delta_x[7] + nom_x[7];
   out_6497612007031226454[8] = delta_x[8] + nom_x[8];
   out_6497612007031226454[9] = delta_x[9] + nom_x[9];
   out_6497612007031226454[10] = delta_x[10] + nom_x[10];
   out_6497612007031226454[11] = delta_x[11] + nom_x[11];
   out_6497612007031226454[12] = delta_x[12] + nom_x[12];
   out_6497612007031226454[13] = delta_x[13] + nom_x[13];
   out_6497612007031226454[14] = delta_x[14] + nom_x[14];
   out_6497612007031226454[15] = delta_x[15] + nom_x[15];
   out_6497612007031226454[16] = delta_x[16] + nom_x[16];
   out_6497612007031226454[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_520175780762341028) {
   out_520175780762341028[0] = -nom_x[0] + true_x[0];
   out_520175780762341028[1] = -nom_x[1] + true_x[1];
   out_520175780762341028[2] = -nom_x[2] + true_x[2];
   out_520175780762341028[3] = -nom_x[3] + true_x[3];
   out_520175780762341028[4] = -nom_x[4] + true_x[4];
   out_520175780762341028[5] = -nom_x[5] + true_x[5];
   out_520175780762341028[6] = -nom_x[6] + true_x[6];
   out_520175780762341028[7] = -nom_x[7] + true_x[7];
   out_520175780762341028[8] = -nom_x[8] + true_x[8];
   out_520175780762341028[9] = -nom_x[9] + true_x[9];
   out_520175780762341028[10] = -nom_x[10] + true_x[10];
   out_520175780762341028[11] = -nom_x[11] + true_x[11];
   out_520175780762341028[12] = -nom_x[12] + true_x[12];
   out_520175780762341028[13] = -nom_x[13] + true_x[13];
   out_520175780762341028[14] = -nom_x[14] + true_x[14];
   out_520175780762341028[15] = -nom_x[15] + true_x[15];
   out_520175780762341028[16] = -nom_x[16] + true_x[16];
   out_520175780762341028[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_7184773497325296525) {
   out_7184773497325296525[0] = 1.0;
   out_7184773497325296525[1] = 0.0;
   out_7184773497325296525[2] = 0.0;
   out_7184773497325296525[3] = 0.0;
   out_7184773497325296525[4] = 0.0;
   out_7184773497325296525[5] = 0.0;
   out_7184773497325296525[6] = 0.0;
   out_7184773497325296525[7] = 0.0;
   out_7184773497325296525[8] = 0.0;
   out_7184773497325296525[9] = 0.0;
   out_7184773497325296525[10] = 0.0;
   out_7184773497325296525[11] = 0.0;
   out_7184773497325296525[12] = 0.0;
   out_7184773497325296525[13] = 0.0;
   out_7184773497325296525[14] = 0.0;
   out_7184773497325296525[15] = 0.0;
   out_7184773497325296525[16] = 0.0;
   out_7184773497325296525[17] = 0.0;
   out_7184773497325296525[18] = 0.0;
   out_7184773497325296525[19] = 1.0;
   out_7184773497325296525[20] = 0.0;
   out_7184773497325296525[21] = 0.0;
   out_7184773497325296525[22] = 0.0;
   out_7184773497325296525[23] = 0.0;
   out_7184773497325296525[24] = 0.0;
   out_7184773497325296525[25] = 0.0;
   out_7184773497325296525[26] = 0.0;
   out_7184773497325296525[27] = 0.0;
   out_7184773497325296525[28] = 0.0;
   out_7184773497325296525[29] = 0.0;
   out_7184773497325296525[30] = 0.0;
   out_7184773497325296525[31] = 0.0;
   out_7184773497325296525[32] = 0.0;
   out_7184773497325296525[33] = 0.0;
   out_7184773497325296525[34] = 0.0;
   out_7184773497325296525[35] = 0.0;
   out_7184773497325296525[36] = 0.0;
   out_7184773497325296525[37] = 0.0;
   out_7184773497325296525[38] = 1.0;
   out_7184773497325296525[39] = 0.0;
   out_7184773497325296525[40] = 0.0;
   out_7184773497325296525[41] = 0.0;
   out_7184773497325296525[42] = 0.0;
   out_7184773497325296525[43] = 0.0;
   out_7184773497325296525[44] = 0.0;
   out_7184773497325296525[45] = 0.0;
   out_7184773497325296525[46] = 0.0;
   out_7184773497325296525[47] = 0.0;
   out_7184773497325296525[48] = 0.0;
   out_7184773497325296525[49] = 0.0;
   out_7184773497325296525[50] = 0.0;
   out_7184773497325296525[51] = 0.0;
   out_7184773497325296525[52] = 0.0;
   out_7184773497325296525[53] = 0.0;
   out_7184773497325296525[54] = 0.0;
   out_7184773497325296525[55] = 0.0;
   out_7184773497325296525[56] = 0.0;
   out_7184773497325296525[57] = 1.0;
   out_7184773497325296525[58] = 0.0;
   out_7184773497325296525[59] = 0.0;
   out_7184773497325296525[60] = 0.0;
   out_7184773497325296525[61] = 0.0;
   out_7184773497325296525[62] = 0.0;
   out_7184773497325296525[63] = 0.0;
   out_7184773497325296525[64] = 0.0;
   out_7184773497325296525[65] = 0.0;
   out_7184773497325296525[66] = 0.0;
   out_7184773497325296525[67] = 0.0;
   out_7184773497325296525[68] = 0.0;
   out_7184773497325296525[69] = 0.0;
   out_7184773497325296525[70] = 0.0;
   out_7184773497325296525[71] = 0.0;
   out_7184773497325296525[72] = 0.0;
   out_7184773497325296525[73] = 0.0;
   out_7184773497325296525[74] = 0.0;
   out_7184773497325296525[75] = 0.0;
   out_7184773497325296525[76] = 1.0;
   out_7184773497325296525[77] = 0.0;
   out_7184773497325296525[78] = 0.0;
   out_7184773497325296525[79] = 0.0;
   out_7184773497325296525[80] = 0.0;
   out_7184773497325296525[81] = 0.0;
   out_7184773497325296525[82] = 0.0;
   out_7184773497325296525[83] = 0.0;
   out_7184773497325296525[84] = 0.0;
   out_7184773497325296525[85] = 0.0;
   out_7184773497325296525[86] = 0.0;
   out_7184773497325296525[87] = 0.0;
   out_7184773497325296525[88] = 0.0;
   out_7184773497325296525[89] = 0.0;
   out_7184773497325296525[90] = 0.0;
   out_7184773497325296525[91] = 0.0;
   out_7184773497325296525[92] = 0.0;
   out_7184773497325296525[93] = 0.0;
   out_7184773497325296525[94] = 0.0;
   out_7184773497325296525[95] = 1.0;
   out_7184773497325296525[96] = 0.0;
   out_7184773497325296525[97] = 0.0;
   out_7184773497325296525[98] = 0.0;
   out_7184773497325296525[99] = 0.0;
   out_7184773497325296525[100] = 0.0;
   out_7184773497325296525[101] = 0.0;
   out_7184773497325296525[102] = 0.0;
   out_7184773497325296525[103] = 0.0;
   out_7184773497325296525[104] = 0.0;
   out_7184773497325296525[105] = 0.0;
   out_7184773497325296525[106] = 0.0;
   out_7184773497325296525[107] = 0.0;
   out_7184773497325296525[108] = 0.0;
   out_7184773497325296525[109] = 0.0;
   out_7184773497325296525[110] = 0.0;
   out_7184773497325296525[111] = 0.0;
   out_7184773497325296525[112] = 0.0;
   out_7184773497325296525[113] = 0.0;
   out_7184773497325296525[114] = 1.0;
   out_7184773497325296525[115] = 0.0;
   out_7184773497325296525[116] = 0.0;
   out_7184773497325296525[117] = 0.0;
   out_7184773497325296525[118] = 0.0;
   out_7184773497325296525[119] = 0.0;
   out_7184773497325296525[120] = 0.0;
   out_7184773497325296525[121] = 0.0;
   out_7184773497325296525[122] = 0.0;
   out_7184773497325296525[123] = 0.0;
   out_7184773497325296525[124] = 0.0;
   out_7184773497325296525[125] = 0.0;
   out_7184773497325296525[126] = 0.0;
   out_7184773497325296525[127] = 0.0;
   out_7184773497325296525[128] = 0.0;
   out_7184773497325296525[129] = 0.0;
   out_7184773497325296525[130] = 0.0;
   out_7184773497325296525[131] = 0.0;
   out_7184773497325296525[132] = 0.0;
   out_7184773497325296525[133] = 1.0;
   out_7184773497325296525[134] = 0.0;
   out_7184773497325296525[135] = 0.0;
   out_7184773497325296525[136] = 0.0;
   out_7184773497325296525[137] = 0.0;
   out_7184773497325296525[138] = 0.0;
   out_7184773497325296525[139] = 0.0;
   out_7184773497325296525[140] = 0.0;
   out_7184773497325296525[141] = 0.0;
   out_7184773497325296525[142] = 0.0;
   out_7184773497325296525[143] = 0.0;
   out_7184773497325296525[144] = 0.0;
   out_7184773497325296525[145] = 0.0;
   out_7184773497325296525[146] = 0.0;
   out_7184773497325296525[147] = 0.0;
   out_7184773497325296525[148] = 0.0;
   out_7184773497325296525[149] = 0.0;
   out_7184773497325296525[150] = 0.0;
   out_7184773497325296525[151] = 0.0;
   out_7184773497325296525[152] = 1.0;
   out_7184773497325296525[153] = 0.0;
   out_7184773497325296525[154] = 0.0;
   out_7184773497325296525[155] = 0.0;
   out_7184773497325296525[156] = 0.0;
   out_7184773497325296525[157] = 0.0;
   out_7184773497325296525[158] = 0.0;
   out_7184773497325296525[159] = 0.0;
   out_7184773497325296525[160] = 0.0;
   out_7184773497325296525[161] = 0.0;
   out_7184773497325296525[162] = 0.0;
   out_7184773497325296525[163] = 0.0;
   out_7184773497325296525[164] = 0.0;
   out_7184773497325296525[165] = 0.0;
   out_7184773497325296525[166] = 0.0;
   out_7184773497325296525[167] = 0.0;
   out_7184773497325296525[168] = 0.0;
   out_7184773497325296525[169] = 0.0;
   out_7184773497325296525[170] = 0.0;
   out_7184773497325296525[171] = 1.0;
   out_7184773497325296525[172] = 0.0;
   out_7184773497325296525[173] = 0.0;
   out_7184773497325296525[174] = 0.0;
   out_7184773497325296525[175] = 0.0;
   out_7184773497325296525[176] = 0.0;
   out_7184773497325296525[177] = 0.0;
   out_7184773497325296525[178] = 0.0;
   out_7184773497325296525[179] = 0.0;
   out_7184773497325296525[180] = 0.0;
   out_7184773497325296525[181] = 0.0;
   out_7184773497325296525[182] = 0.0;
   out_7184773497325296525[183] = 0.0;
   out_7184773497325296525[184] = 0.0;
   out_7184773497325296525[185] = 0.0;
   out_7184773497325296525[186] = 0.0;
   out_7184773497325296525[187] = 0.0;
   out_7184773497325296525[188] = 0.0;
   out_7184773497325296525[189] = 0.0;
   out_7184773497325296525[190] = 1.0;
   out_7184773497325296525[191] = 0.0;
   out_7184773497325296525[192] = 0.0;
   out_7184773497325296525[193] = 0.0;
   out_7184773497325296525[194] = 0.0;
   out_7184773497325296525[195] = 0.0;
   out_7184773497325296525[196] = 0.0;
   out_7184773497325296525[197] = 0.0;
   out_7184773497325296525[198] = 0.0;
   out_7184773497325296525[199] = 0.0;
   out_7184773497325296525[200] = 0.0;
   out_7184773497325296525[201] = 0.0;
   out_7184773497325296525[202] = 0.0;
   out_7184773497325296525[203] = 0.0;
   out_7184773497325296525[204] = 0.0;
   out_7184773497325296525[205] = 0.0;
   out_7184773497325296525[206] = 0.0;
   out_7184773497325296525[207] = 0.0;
   out_7184773497325296525[208] = 0.0;
   out_7184773497325296525[209] = 1.0;
   out_7184773497325296525[210] = 0.0;
   out_7184773497325296525[211] = 0.0;
   out_7184773497325296525[212] = 0.0;
   out_7184773497325296525[213] = 0.0;
   out_7184773497325296525[214] = 0.0;
   out_7184773497325296525[215] = 0.0;
   out_7184773497325296525[216] = 0.0;
   out_7184773497325296525[217] = 0.0;
   out_7184773497325296525[218] = 0.0;
   out_7184773497325296525[219] = 0.0;
   out_7184773497325296525[220] = 0.0;
   out_7184773497325296525[221] = 0.0;
   out_7184773497325296525[222] = 0.0;
   out_7184773497325296525[223] = 0.0;
   out_7184773497325296525[224] = 0.0;
   out_7184773497325296525[225] = 0.0;
   out_7184773497325296525[226] = 0.0;
   out_7184773497325296525[227] = 0.0;
   out_7184773497325296525[228] = 1.0;
   out_7184773497325296525[229] = 0.0;
   out_7184773497325296525[230] = 0.0;
   out_7184773497325296525[231] = 0.0;
   out_7184773497325296525[232] = 0.0;
   out_7184773497325296525[233] = 0.0;
   out_7184773497325296525[234] = 0.0;
   out_7184773497325296525[235] = 0.0;
   out_7184773497325296525[236] = 0.0;
   out_7184773497325296525[237] = 0.0;
   out_7184773497325296525[238] = 0.0;
   out_7184773497325296525[239] = 0.0;
   out_7184773497325296525[240] = 0.0;
   out_7184773497325296525[241] = 0.0;
   out_7184773497325296525[242] = 0.0;
   out_7184773497325296525[243] = 0.0;
   out_7184773497325296525[244] = 0.0;
   out_7184773497325296525[245] = 0.0;
   out_7184773497325296525[246] = 0.0;
   out_7184773497325296525[247] = 1.0;
   out_7184773497325296525[248] = 0.0;
   out_7184773497325296525[249] = 0.0;
   out_7184773497325296525[250] = 0.0;
   out_7184773497325296525[251] = 0.0;
   out_7184773497325296525[252] = 0.0;
   out_7184773497325296525[253] = 0.0;
   out_7184773497325296525[254] = 0.0;
   out_7184773497325296525[255] = 0.0;
   out_7184773497325296525[256] = 0.0;
   out_7184773497325296525[257] = 0.0;
   out_7184773497325296525[258] = 0.0;
   out_7184773497325296525[259] = 0.0;
   out_7184773497325296525[260] = 0.0;
   out_7184773497325296525[261] = 0.0;
   out_7184773497325296525[262] = 0.0;
   out_7184773497325296525[263] = 0.0;
   out_7184773497325296525[264] = 0.0;
   out_7184773497325296525[265] = 0.0;
   out_7184773497325296525[266] = 1.0;
   out_7184773497325296525[267] = 0.0;
   out_7184773497325296525[268] = 0.0;
   out_7184773497325296525[269] = 0.0;
   out_7184773497325296525[270] = 0.0;
   out_7184773497325296525[271] = 0.0;
   out_7184773497325296525[272] = 0.0;
   out_7184773497325296525[273] = 0.0;
   out_7184773497325296525[274] = 0.0;
   out_7184773497325296525[275] = 0.0;
   out_7184773497325296525[276] = 0.0;
   out_7184773497325296525[277] = 0.0;
   out_7184773497325296525[278] = 0.0;
   out_7184773497325296525[279] = 0.0;
   out_7184773497325296525[280] = 0.0;
   out_7184773497325296525[281] = 0.0;
   out_7184773497325296525[282] = 0.0;
   out_7184773497325296525[283] = 0.0;
   out_7184773497325296525[284] = 0.0;
   out_7184773497325296525[285] = 1.0;
   out_7184773497325296525[286] = 0.0;
   out_7184773497325296525[287] = 0.0;
   out_7184773497325296525[288] = 0.0;
   out_7184773497325296525[289] = 0.0;
   out_7184773497325296525[290] = 0.0;
   out_7184773497325296525[291] = 0.0;
   out_7184773497325296525[292] = 0.0;
   out_7184773497325296525[293] = 0.0;
   out_7184773497325296525[294] = 0.0;
   out_7184773497325296525[295] = 0.0;
   out_7184773497325296525[296] = 0.0;
   out_7184773497325296525[297] = 0.0;
   out_7184773497325296525[298] = 0.0;
   out_7184773497325296525[299] = 0.0;
   out_7184773497325296525[300] = 0.0;
   out_7184773497325296525[301] = 0.0;
   out_7184773497325296525[302] = 0.0;
   out_7184773497325296525[303] = 0.0;
   out_7184773497325296525[304] = 1.0;
   out_7184773497325296525[305] = 0.0;
   out_7184773497325296525[306] = 0.0;
   out_7184773497325296525[307] = 0.0;
   out_7184773497325296525[308] = 0.0;
   out_7184773497325296525[309] = 0.0;
   out_7184773497325296525[310] = 0.0;
   out_7184773497325296525[311] = 0.0;
   out_7184773497325296525[312] = 0.0;
   out_7184773497325296525[313] = 0.0;
   out_7184773497325296525[314] = 0.0;
   out_7184773497325296525[315] = 0.0;
   out_7184773497325296525[316] = 0.0;
   out_7184773497325296525[317] = 0.0;
   out_7184773497325296525[318] = 0.0;
   out_7184773497325296525[319] = 0.0;
   out_7184773497325296525[320] = 0.0;
   out_7184773497325296525[321] = 0.0;
   out_7184773497325296525[322] = 0.0;
   out_7184773497325296525[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_2766655883216943986) {
   out_2766655883216943986[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_2766655883216943986[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_2766655883216943986[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_2766655883216943986[3] = dt*state[12] + state[3];
   out_2766655883216943986[4] = dt*state[13] + state[4];
   out_2766655883216943986[5] = dt*state[14] + state[5];
   out_2766655883216943986[6] = state[6];
   out_2766655883216943986[7] = state[7];
   out_2766655883216943986[8] = state[8];
   out_2766655883216943986[9] = state[9];
   out_2766655883216943986[10] = state[10];
   out_2766655883216943986[11] = state[11];
   out_2766655883216943986[12] = state[12];
   out_2766655883216943986[13] = state[13];
   out_2766655883216943986[14] = state[14];
   out_2766655883216943986[15] = state[15];
   out_2766655883216943986[16] = state[16];
   out_2766655883216943986[17] = state[17];
}
void F_fun(double *state, double dt, double *out_697776783210423895) {
   out_697776783210423895[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_697776783210423895[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_697776783210423895[2] = 0;
   out_697776783210423895[3] = 0;
   out_697776783210423895[4] = 0;
   out_697776783210423895[5] = 0;
   out_697776783210423895[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_697776783210423895[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_697776783210423895[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_697776783210423895[9] = 0;
   out_697776783210423895[10] = 0;
   out_697776783210423895[11] = 0;
   out_697776783210423895[12] = 0;
   out_697776783210423895[13] = 0;
   out_697776783210423895[14] = 0;
   out_697776783210423895[15] = 0;
   out_697776783210423895[16] = 0;
   out_697776783210423895[17] = 0;
   out_697776783210423895[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_697776783210423895[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_697776783210423895[20] = 0;
   out_697776783210423895[21] = 0;
   out_697776783210423895[22] = 0;
   out_697776783210423895[23] = 0;
   out_697776783210423895[24] = 0;
   out_697776783210423895[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_697776783210423895[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_697776783210423895[27] = 0;
   out_697776783210423895[28] = 0;
   out_697776783210423895[29] = 0;
   out_697776783210423895[30] = 0;
   out_697776783210423895[31] = 0;
   out_697776783210423895[32] = 0;
   out_697776783210423895[33] = 0;
   out_697776783210423895[34] = 0;
   out_697776783210423895[35] = 0;
   out_697776783210423895[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_697776783210423895[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_697776783210423895[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_697776783210423895[39] = 0;
   out_697776783210423895[40] = 0;
   out_697776783210423895[41] = 0;
   out_697776783210423895[42] = 0;
   out_697776783210423895[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_697776783210423895[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_697776783210423895[45] = 0;
   out_697776783210423895[46] = 0;
   out_697776783210423895[47] = 0;
   out_697776783210423895[48] = 0;
   out_697776783210423895[49] = 0;
   out_697776783210423895[50] = 0;
   out_697776783210423895[51] = 0;
   out_697776783210423895[52] = 0;
   out_697776783210423895[53] = 0;
   out_697776783210423895[54] = 0;
   out_697776783210423895[55] = 0;
   out_697776783210423895[56] = 0;
   out_697776783210423895[57] = 1;
   out_697776783210423895[58] = 0;
   out_697776783210423895[59] = 0;
   out_697776783210423895[60] = 0;
   out_697776783210423895[61] = 0;
   out_697776783210423895[62] = 0;
   out_697776783210423895[63] = 0;
   out_697776783210423895[64] = 0;
   out_697776783210423895[65] = 0;
   out_697776783210423895[66] = dt;
   out_697776783210423895[67] = 0;
   out_697776783210423895[68] = 0;
   out_697776783210423895[69] = 0;
   out_697776783210423895[70] = 0;
   out_697776783210423895[71] = 0;
   out_697776783210423895[72] = 0;
   out_697776783210423895[73] = 0;
   out_697776783210423895[74] = 0;
   out_697776783210423895[75] = 0;
   out_697776783210423895[76] = 1;
   out_697776783210423895[77] = 0;
   out_697776783210423895[78] = 0;
   out_697776783210423895[79] = 0;
   out_697776783210423895[80] = 0;
   out_697776783210423895[81] = 0;
   out_697776783210423895[82] = 0;
   out_697776783210423895[83] = 0;
   out_697776783210423895[84] = 0;
   out_697776783210423895[85] = dt;
   out_697776783210423895[86] = 0;
   out_697776783210423895[87] = 0;
   out_697776783210423895[88] = 0;
   out_697776783210423895[89] = 0;
   out_697776783210423895[90] = 0;
   out_697776783210423895[91] = 0;
   out_697776783210423895[92] = 0;
   out_697776783210423895[93] = 0;
   out_697776783210423895[94] = 0;
   out_697776783210423895[95] = 1;
   out_697776783210423895[96] = 0;
   out_697776783210423895[97] = 0;
   out_697776783210423895[98] = 0;
   out_697776783210423895[99] = 0;
   out_697776783210423895[100] = 0;
   out_697776783210423895[101] = 0;
   out_697776783210423895[102] = 0;
   out_697776783210423895[103] = 0;
   out_697776783210423895[104] = dt;
   out_697776783210423895[105] = 0;
   out_697776783210423895[106] = 0;
   out_697776783210423895[107] = 0;
   out_697776783210423895[108] = 0;
   out_697776783210423895[109] = 0;
   out_697776783210423895[110] = 0;
   out_697776783210423895[111] = 0;
   out_697776783210423895[112] = 0;
   out_697776783210423895[113] = 0;
   out_697776783210423895[114] = 1;
   out_697776783210423895[115] = 0;
   out_697776783210423895[116] = 0;
   out_697776783210423895[117] = 0;
   out_697776783210423895[118] = 0;
   out_697776783210423895[119] = 0;
   out_697776783210423895[120] = 0;
   out_697776783210423895[121] = 0;
   out_697776783210423895[122] = 0;
   out_697776783210423895[123] = 0;
   out_697776783210423895[124] = 0;
   out_697776783210423895[125] = 0;
   out_697776783210423895[126] = 0;
   out_697776783210423895[127] = 0;
   out_697776783210423895[128] = 0;
   out_697776783210423895[129] = 0;
   out_697776783210423895[130] = 0;
   out_697776783210423895[131] = 0;
   out_697776783210423895[132] = 0;
   out_697776783210423895[133] = 1;
   out_697776783210423895[134] = 0;
   out_697776783210423895[135] = 0;
   out_697776783210423895[136] = 0;
   out_697776783210423895[137] = 0;
   out_697776783210423895[138] = 0;
   out_697776783210423895[139] = 0;
   out_697776783210423895[140] = 0;
   out_697776783210423895[141] = 0;
   out_697776783210423895[142] = 0;
   out_697776783210423895[143] = 0;
   out_697776783210423895[144] = 0;
   out_697776783210423895[145] = 0;
   out_697776783210423895[146] = 0;
   out_697776783210423895[147] = 0;
   out_697776783210423895[148] = 0;
   out_697776783210423895[149] = 0;
   out_697776783210423895[150] = 0;
   out_697776783210423895[151] = 0;
   out_697776783210423895[152] = 1;
   out_697776783210423895[153] = 0;
   out_697776783210423895[154] = 0;
   out_697776783210423895[155] = 0;
   out_697776783210423895[156] = 0;
   out_697776783210423895[157] = 0;
   out_697776783210423895[158] = 0;
   out_697776783210423895[159] = 0;
   out_697776783210423895[160] = 0;
   out_697776783210423895[161] = 0;
   out_697776783210423895[162] = 0;
   out_697776783210423895[163] = 0;
   out_697776783210423895[164] = 0;
   out_697776783210423895[165] = 0;
   out_697776783210423895[166] = 0;
   out_697776783210423895[167] = 0;
   out_697776783210423895[168] = 0;
   out_697776783210423895[169] = 0;
   out_697776783210423895[170] = 0;
   out_697776783210423895[171] = 1;
   out_697776783210423895[172] = 0;
   out_697776783210423895[173] = 0;
   out_697776783210423895[174] = 0;
   out_697776783210423895[175] = 0;
   out_697776783210423895[176] = 0;
   out_697776783210423895[177] = 0;
   out_697776783210423895[178] = 0;
   out_697776783210423895[179] = 0;
   out_697776783210423895[180] = 0;
   out_697776783210423895[181] = 0;
   out_697776783210423895[182] = 0;
   out_697776783210423895[183] = 0;
   out_697776783210423895[184] = 0;
   out_697776783210423895[185] = 0;
   out_697776783210423895[186] = 0;
   out_697776783210423895[187] = 0;
   out_697776783210423895[188] = 0;
   out_697776783210423895[189] = 0;
   out_697776783210423895[190] = 1;
   out_697776783210423895[191] = 0;
   out_697776783210423895[192] = 0;
   out_697776783210423895[193] = 0;
   out_697776783210423895[194] = 0;
   out_697776783210423895[195] = 0;
   out_697776783210423895[196] = 0;
   out_697776783210423895[197] = 0;
   out_697776783210423895[198] = 0;
   out_697776783210423895[199] = 0;
   out_697776783210423895[200] = 0;
   out_697776783210423895[201] = 0;
   out_697776783210423895[202] = 0;
   out_697776783210423895[203] = 0;
   out_697776783210423895[204] = 0;
   out_697776783210423895[205] = 0;
   out_697776783210423895[206] = 0;
   out_697776783210423895[207] = 0;
   out_697776783210423895[208] = 0;
   out_697776783210423895[209] = 1;
   out_697776783210423895[210] = 0;
   out_697776783210423895[211] = 0;
   out_697776783210423895[212] = 0;
   out_697776783210423895[213] = 0;
   out_697776783210423895[214] = 0;
   out_697776783210423895[215] = 0;
   out_697776783210423895[216] = 0;
   out_697776783210423895[217] = 0;
   out_697776783210423895[218] = 0;
   out_697776783210423895[219] = 0;
   out_697776783210423895[220] = 0;
   out_697776783210423895[221] = 0;
   out_697776783210423895[222] = 0;
   out_697776783210423895[223] = 0;
   out_697776783210423895[224] = 0;
   out_697776783210423895[225] = 0;
   out_697776783210423895[226] = 0;
   out_697776783210423895[227] = 0;
   out_697776783210423895[228] = 1;
   out_697776783210423895[229] = 0;
   out_697776783210423895[230] = 0;
   out_697776783210423895[231] = 0;
   out_697776783210423895[232] = 0;
   out_697776783210423895[233] = 0;
   out_697776783210423895[234] = 0;
   out_697776783210423895[235] = 0;
   out_697776783210423895[236] = 0;
   out_697776783210423895[237] = 0;
   out_697776783210423895[238] = 0;
   out_697776783210423895[239] = 0;
   out_697776783210423895[240] = 0;
   out_697776783210423895[241] = 0;
   out_697776783210423895[242] = 0;
   out_697776783210423895[243] = 0;
   out_697776783210423895[244] = 0;
   out_697776783210423895[245] = 0;
   out_697776783210423895[246] = 0;
   out_697776783210423895[247] = 1;
   out_697776783210423895[248] = 0;
   out_697776783210423895[249] = 0;
   out_697776783210423895[250] = 0;
   out_697776783210423895[251] = 0;
   out_697776783210423895[252] = 0;
   out_697776783210423895[253] = 0;
   out_697776783210423895[254] = 0;
   out_697776783210423895[255] = 0;
   out_697776783210423895[256] = 0;
   out_697776783210423895[257] = 0;
   out_697776783210423895[258] = 0;
   out_697776783210423895[259] = 0;
   out_697776783210423895[260] = 0;
   out_697776783210423895[261] = 0;
   out_697776783210423895[262] = 0;
   out_697776783210423895[263] = 0;
   out_697776783210423895[264] = 0;
   out_697776783210423895[265] = 0;
   out_697776783210423895[266] = 1;
   out_697776783210423895[267] = 0;
   out_697776783210423895[268] = 0;
   out_697776783210423895[269] = 0;
   out_697776783210423895[270] = 0;
   out_697776783210423895[271] = 0;
   out_697776783210423895[272] = 0;
   out_697776783210423895[273] = 0;
   out_697776783210423895[274] = 0;
   out_697776783210423895[275] = 0;
   out_697776783210423895[276] = 0;
   out_697776783210423895[277] = 0;
   out_697776783210423895[278] = 0;
   out_697776783210423895[279] = 0;
   out_697776783210423895[280] = 0;
   out_697776783210423895[281] = 0;
   out_697776783210423895[282] = 0;
   out_697776783210423895[283] = 0;
   out_697776783210423895[284] = 0;
   out_697776783210423895[285] = 1;
   out_697776783210423895[286] = 0;
   out_697776783210423895[287] = 0;
   out_697776783210423895[288] = 0;
   out_697776783210423895[289] = 0;
   out_697776783210423895[290] = 0;
   out_697776783210423895[291] = 0;
   out_697776783210423895[292] = 0;
   out_697776783210423895[293] = 0;
   out_697776783210423895[294] = 0;
   out_697776783210423895[295] = 0;
   out_697776783210423895[296] = 0;
   out_697776783210423895[297] = 0;
   out_697776783210423895[298] = 0;
   out_697776783210423895[299] = 0;
   out_697776783210423895[300] = 0;
   out_697776783210423895[301] = 0;
   out_697776783210423895[302] = 0;
   out_697776783210423895[303] = 0;
   out_697776783210423895[304] = 1;
   out_697776783210423895[305] = 0;
   out_697776783210423895[306] = 0;
   out_697776783210423895[307] = 0;
   out_697776783210423895[308] = 0;
   out_697776783210423895[309] = 0;
   out_697776783210423895[310] = 0;
   out_697776783210423895[311] = 0;
   out_697776783210423895[312] = 0;
   out_697776783210423895[313] = 0;
   out_697776783210423895[314] = 0;
   out_697776783210423895[315] = 0;
   out_697776783210423895[316] = 0;
   out_697776783210423895[317] = 0;
   out_697776783210423895[318] = 0;
   out_697776783210423895[319] = 0;
   out_697776783210423895[320] = 0;
   out_697776783210423895[321] = 0;
   out_697776783210423895[322] = 0;
   out_697776783210423895[323] = 1;
}
void h_4(double *state, double *unused, double *out_1876483272416762279) {
   out_1876483272416762279[0] = state[6] + state[9];
   out_1876483272416762279[1] = state[7] + state[10];
   out_1876483272416762279[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_7987748497593305838) {
   out_7987748497593305838[0] = 0;
   out_7987748497593305838[1] = 0;
   out_7987748497593305838[2] = 0;
   out_7987748497593305838[3] = 0;
   out_7987748497593305838[4] = 0;
   out_7987748497593305838[5] = 0;
   out_7987748497593305838[6] = 1;
   out_7987748497593305838[7] = 0;
   out_7987748497593305838[8] = 0;
   out_7987748497593305838[9] = 1;
   out_7987748497593305838[10] = 0;
   out_7987748497593305838[11] = 0;
   out_7987748497593305838[12] = 0;
   out_7987748497593305838[13] = 0;
   out_7987748497593305838[14] = 0;
   out_7987748497593305838[15] = 0;
   out_7987748497593305838[16] = 0;
   out_7987748497593305838[17] = 0;
   out_7987748497593305838[18] = 0;
   out_7987748497593305838[19] = 0;
   out_7987748497593305838[20] = 0;
   out_7987748497593305838[21] = 0;
   out_7987748497593305838[22] = 0;
   out_7987748497593305838[23] = 0;
   out_7987748497593305838[24] = 0;
   out_7987748497593305838[25] = 1;
   out_7987748497593305838[26] = 0;
   out_7987748497593305838[27] = 0;
   out_7987748497593305838[28] = 1;
   out_7987748497593305838[29] = 0;
   out_7987748497593305838[30] = 0;
   out_7987748497593305838[31] = 0;
   out_7987748497593305838[32] = 0;
   out_7987748497593305838[33] = 0;
   out_7987748497593305838[34] = 0;
   out_7987748497593305838[35] = 0;
   out_7987748497593305838[36] = 0;
   out_7987748497593305838[37] = 0;
   out_7987748497593305838[38] = 0;
   out_7987748497593305838[39] = 0;
   out_7987748497593305838[40] = 0;
   out_7987748497593305838[41] = 0;
   out_7987748497593305838[42] = 0;
   out_7987748497593305838[43] = 0;
   out_7987748497593305838[44] = 1;
   out_7987748497593305838[45] = 0;
   out_7987748497593305838[46] = 0;
   out_7987748497593305838[47] = 1;
   out_7987748497593305838[48] = 0;
   out_7987748497593305838[49] = 0;
   out_7987748497593305838[50] = 0;
   out_7987748497593305838[51] = 0;
   out_7987748497593305838[52] = 0;
   out_7987748497593305838[53] = 0;
}
void h_10(double *state, double *unused, double *out_7754487980486677888) {
   out_7754487980486677888[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_7754487980486677888[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_7754487980486677888[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_7105941813732070269) {
   out_7105941813732070269[0] = 0;
   out_7105941813732070269[1] = 9.8100000000000005*cos(state[1]);
   out_7105941813732070269[2] = 0;
   out_7105941813732070269[3] = 0;
   out_7105941813732070269[4] = -state[8];
   out_7105941813732070269[5] = state[7];
   out_7105941813732070269[6] = 0;
   out_7105941813732070269[7] = state[5];
   out_7105941813732070269[8] = -state[4];
   out_7105941813732070269[9] = 0;
   out_7105941813732070269[10] = 0;
   out_7105941813732070269[11] = 0;
   out_7105941813732070269[12] = 1;
   out_7105941813732070269[13] = 0;
   out_7105941813732070269[14] = 0;
   out_7105941813732070269[15] = 1;
   out_7105941813732070269[16] = 0;
   out_7105941813732070269[17] = 0;
   out_7105941813732070269[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_7105941813732070269[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_7105941813732070269[20] = 0;
   out_7105941813732070269[21] = state[8];
   out_7105941813732070269[22] = 0;
   out_7105941813732070269[23] = -state[6];
   out_7105941813732070269[24] = -state[5];
   out_7105941813732070269[25] = 0;
   out_7105941813732070269[26] = state[3];
   out_7105941813732070269[27] = 0;
   out_7105941813732070269[28] = 0;
   out_7105941813732070269[29] = 0;
   out_7105941813732070269[30] = 0;
   out_7105941813732070269[31] = 1;
   out_7105941813732070269[32] = 0;
   out_7105941813732070269[33] = 0;
   out_7105941813732070269[34] = 1;
   out_7105941813732070269[35] = 0;
   out_7105941813732070269[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_7105941813732070269[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_7105941813732070269[38] = 0;
   out_7105941813732070269[39] = -state[7];
   out_7105941813732070269[40] = state[6];
   out_7105941813732070269[41] = 0;
   out_7105941813732070269[42] = state[4];
   out_7105941813732070269[43] = -state[3];
   out_7105941813732070269[44] = 0;
   out_7105941813732070269[45] = 0;
   out_7105941813732070269[46] = 0;
   out_7105941813732070269[47] = 0;
   out_7105941813732070269[48] = 0;
   out_7105941813732070269[49] = 0;
   out_7105941813732070269[50] = 1;
   out_7105941813732070269[51] = 0;
   out_7105941813732070269[52] = 0;
   out_7105941813732070269[53] = 1;
}
void h_13(double *state, double *unused, double *out_1707365773633088351) {
   out_1707365773633088351[0] = state[3];
   out_1707365773633088351[1] = state[4];
   out_1707365773633088351[2] = state[5];
}
void H_13(double *state, double *unused, double *out_7246721750783912977) {
   out_7246721750783912977[0] = 0;
   out_7246721750783912977[1] = 0;
   out_7246721750783912977[2] = 0;
   out_7246721750783912977[3] = 1;
   out_7246721750783912977[4] = 0;
   out_7246721750783912977[5] = 0;
   out_7246721750783912977[6] = 0;
   out_7246721750783912977[7] = 0;
   out_7246721750783912977[8] = 0;
   out_7246721750783912977[9] = 0;
   out_7246721750783912977[10] = 0;
   out_7246721750783912977[11] = 0;
   out_7246721750783912977[12] = 0;
   out_7246721750783912977[13] = 0;
   out_7246721750783912977[14] = 0;
   out_7246721750783912977[15] = 0;
   out_7246721750783912977[16] = 0;
   out_7246721750783912977[17] = 0;
   out_7246721750783912977[18] = 0;
   out_7246721750783912977[19] = 0;
   out_7246721750783912977[20] = 0;
   out_7246721750783912977[21] = 0;
   out_7246721750783912977[22] = 1;
   out_7246721750783912977[23] = 0;
   out_7246721750783912977[24] = 0;
   out_7246721750783912977[25] = 0;
   out_7246721750783912977[26] = 0;
   out_7246721750783912977[27] = 0;
   out_7246721750783912977[28] = 0;
   out_7246721750783912977[29] = 0;
   out_7246721750783912977[30] = 0;
   out_7246721750783912977[31] = 0;
   out_7246721750783912977[32] = 0;
   out_7246721750783912977[33] = 0;
   out_7246721750783912977[34] = 0;
   out_7246721750783912977[35] = 0;
   out_7246721750783912977[36] = 0;
   out_7246721750783912977[37] = 0;
   out_7246721750783912977[38] = 0;
   out_7246721750783912977[39] = 0;
   out_7246721750783912977[40] = 0;
   out_7246721750783912977[41] = 1;
   out_7246721750783912977[42] = 0;
   out_7246721750783912977[43] = 0;
   out_7246721750783912977[44] = 0;
   out_7246721750783912977[45] = 0;
   out_7246721750783912977[46] = 0;
   out_7246721750783912977[47] = 0;
   out_7246721750783912977[48] = 0;
   out_7246721750783912977[49] = 0;
   out_7246721750783912977[50] = 0;
   out_7246721750783912977[51] = 0;
   out_7246721750783912977[52] = 0;
   out_7246721750783912977[53] = 0;
}
void h_14(double *state, double *unused, double *out_7275573614946546347) {
   out_7275573614946546347[0] = state[6];
   out_7275573614946546347[1] = state[7];
   out_7275573614946546347[2] = state[8];
}
void H_14(double *state, double *unused, double *out_6495754719776761249) {
   out_6495754719776761249[0] = 0;
   out_6495754719776761249[1] = 0;
   out_6495754719776761249[2] = 0;
   out_6495754719776761249[3] = 0;
   out_6495754719776761249[4] = 0;
   out_6495754719776761249[5] = 0;
   out_6495754719776761249[6] = 1;
   out_6495754719776761249[7] = 0;
   out_6495754719776761249[8] = 0;
   out_6495754719776761249[9] = 0;
   out_6495754719776761249[10] = 0;
   out_6495754719776761249[11] = 0;
   out_6495754719776761249[12] = 0;
   out_6495754719776761249[13] = 0;
   out_6495754719776761249[14] = 0;
   out_6495754719776761249[15] = 0;
   out_6495754719776761249[16] = 0;
   out_6495754719776761249[17] = 0;
   out_6495754719776761249[18] = 0;
   out_6495754719776761249[19] = 0;
   out_6495754719776761249[20] = 0;
   out_6495754719776761249[21] = 0;
   out_6495754719776761249[22] = 0;
   out_6495754719776761249[23] = 0;
   out_6495754719776761249[24] = 0;
   out_6495754719776761249[25] = 1;
   out_6495754719776761249[26] = 0;
   out_6495754719776761249[27] = 0;
   out_6495754719776761249[28] = 0;
   out_6495754719776761249[29] = 0;
   out_6495754719776761249[30] = 0;
   out_6495754719776761249[31] = 0;
   out_6495754719776761249[32] = 0;
   out_6495754719776761249[33] = 0;
   out_6495754719776761249[34] = 0;
   out_6495754719776761249[35] = 0;
   out_6495754719776761249[36] = 0;
   out_6495754719776761249[37] = 0;
   out_6495754719776761249[38] = 0;
   out_6495754719776761249[39] = 0;
   out_6495754719776761249[40] = 0;
   out_6495754719776761249[41] = 0;
   out_6495754719776761249[42] = 0;
   out_6495754719776761249[43] = 0;
   out_6495754719776761249[44] = 1;
   out_6495754719776761249[45] = 0;
   out_6495754719776761249[46] = 0;
   out_6495754719776761249[47] = 0;
   out_6495754719776761249[48] = 0;
   out_6495754719776761249[49] = 0;
   out_6495754719776761249[50] = 0;
   out_6495754719776761249[51] = 0;
   out_6495754719776761249[52] = 0;
   out_6495754719776761249[53] = 0;
}
#include <eigen3/Eigen/Dense>
#include <iostream>

typedef Eigen::Matrix<double, DIM, DIM, Eigen::RowMajor> DDM;
typedef Eigen::Matrix<double, EDIM, EDIM, Eigen::RowMajor> EEM;
typedef Eigen::Matrix<double, DIM, EDIM, Eigen::RowMajor> DEM;

void predict(double *in_x, double *in_P, double *in_Q, double dt) {
  typedef Eigen::Matrix<double, MEDIM, MEDIM, Eigen::RowMajor> RRM;

  double nx[DIM] = {0};
  double in_F[EDIM*EDIM] = {0};

  // functions from sympy
  f_fun(in_x, dt, nx);
  F_fun(in_x, dt, in_F);


  EEM F(in_F);
  EEM P(in_P);
  EEM Q(in_Q);

  RRM F_main = F.topLeftCorner(MEDIM, MEDIM);
  P.topLeftCorner(MEDIM, MEDIM) = (F_main * P.topLeftCorner(MEDIM, MEDIM)) * F_main.transpose();
  P.topRightCorner(MEDIM, EDIM - MEDIM) = F_main * P.topRightCorner(MEDIM, EDIM - MEDIM);
  P.bottomLeftCorner(EDIM - MEDIM, MEDIM) = P.bottomLeftCorner(EDIM - MEDIM, MEDIM) * F_main.transpose();

  P = P + dt*Q;

  // copy out state
  memcpy(in_x, nx, DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
}

// note: extra_args dim only correct when null space projecting
// otherwise 1
template <int ZDIM, int EADIM, bool MAHA_TEST>
void update(double *in_x, double *in_P, Hfun h_fun, Hfun H_fun, Hfun Hea_fun, double *in_z, double *in_R, double *in_ea, double MAHA_THRESHOLD) {
  typedef Eigen::Matrix<double, ZDIM, ZDIM, Eigen::RowMajor> ZZM;
  typedef Eigen::Matrix<double, ZDIM, DIM, Eigen::RowMajor> ZDM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, EDIM, Eigen::RowMajor> XEM;
  //typedef Eigen::Matrix<double, EDIM, ZDIM, Eigen::RowMajor> EZM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, 1> X1M;
  typedef Eigen::Matrix<double, Eigen::Dynamic, Eigen::Dynamic, Eigen::RowMajor> XXM;

  double in_hx[ZDIM] = {0};
  double in_H[ZDIM * DIM] = {0};
  double in_H_mod[EDIM * DIM] = {0};
  double delta_x[EDIM] = {0};
  double x_new[DIM] = {0};


  // state x, P
  Eigen::Matrix<double, ZDIM, 1> z(in_z);
  EEM P(in_P);
  ZZM pre_R(in_R);

  // functions from sympy
  h_fun(in_x, in_ea, in_hx);
  H_fun(in_x, in_ea, in_H);
  ZDM pre_H(in_H);

  // get y (y = z - hx)
  Eigen::Matrix<double, ZDIM, 1> pre_y(in_hx); pre_y = z - pre_y;
  X1M y; XXM H; XXM R;
  if (Hea_fun){
    typedef Eigen::Matrix<double, ZDIM, EADIM, Eigen::RowMajor> ZAM;
    double in_Hea[ZDIM * EADIM] = {0};
    Hea_fun(in_x, in_ea, in_Hea);
    ZAM Hea(in_Hea);
    XXM A = Hea.transpose().fullPivLu().kernel();


    y = A.transpose() * pre_y;
    H = A.transpose() * pre_H;
    R = A.transpose() * pre_R * A;
  } else {
    y = pre_y;
    H = pre_H;
    R = pre_R;
  }
  // get modified H
  H_mod_fun(in_x, in_H_mod);
  DEM H_mod(in_H_mod);
  XEM H_err = H * H_mod;

  // Do mahalobis distance test
  if (MAHA_TEST){
    XXM a = (H_err * P * H_err.transpose() + R).inverse();
    double maha_dist = y.transpose() * a * y;
    if (maha_dist > MAHA_THRESHOLD){
      R = 1.0e16 * R;
    }
  }

  // Outlier resilient weighting
  double weight = 1;//(1.5)/(1 + y.squaredNorm()/R.sum());

  // kalman gains and I_KH
  XXM S = ((H_err * P) * H_err.transpose()) + R/weight;
  XEM KT = S.fullPivLu().solve(H_err * P.transpose());
  //EZM K = KT.transpose(); TODO: WHY DOES THIS NOT COMPILE?
  //EZM K = S.fullPivLu().solve(H_err * P.transpose()).transpose();
  //std::cout << "Here is the matrix rot:\n" << K << std::endl;
  EEM I_KH = Eigen::Matrix<double, EDIM, EDIM>::Identity() - (KT.transpose() * H_err);

  // update state by injecting dx
  Eigen::Matrix<double, EDIM, 1> dx(delta_x);
  dx  = (KT.transpose() * y);
  memcpy(delta_x, dx.data(), EDIM * sizeof(double));
  err_fun(in_x, delta_x, x_new);
  Eigen::Matrix<double, DIM, 1> x(x_new);

  // update cov
  P = ((I_KH * P) * I_KH.transpose()) + ((KT.transpose() * R) * KT);

  // copy out state
  memcpy(in_x, x.data(), DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
  memcpy(in_z, y.data(), y.rows() * sizeof(double));
}




}
extern "C" {

void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_4, H_4, NULL, in_z, in_R, in_ea, MAHA_THRESH_4);
}
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_10, H_10, NULL, in_z, in_R, in_ea, MAHA_THRESH_10);
}
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_13, H_13, NULL, in_z, in_R, in_ea, MAHA_THRESH_13);
}
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<3, 3, 0>(in_x, in_P, h_14, H_14, NULL, in_z, in_R, in_ea, MAHA_THRESH_14);
}
void pose_err_fun(double *nom_x, double *delta_x, double *out_6497612007031226454) {
  err_fun(nom_x, delta_x, out_6497612007031226454);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_520175780762341028) {
  inv_err_fun(nom_x, true_x, out_520175780762341028);
}
void pose_H_mod_fun(double *state, double *out_7184773497325296525) {
  H_mod_fun(state, out_7184773497325296525);
}
void pose_f_fun(double *state, double dt, double *out_2766655883216943986) {
  f_fun(state,  dt, out_2766655883216943986);
}
void pose_F_fun(double *state, double dt, double *out_697776783210423895) {
  F_fun(state,  dt, out_697776783210423895);
}
void pose_h_4(double *state, double *unused, double *out_1876483272416762279) {
  h_4(state, unused, out_1876483272416762279);
}
void pose_H_4(double *state, double *unused, double *out_7987748497593305838) {
  H_4(state, unused, out_7987748497593305838);
}
void pose_h_10(double *state, double *unused, double *out_7754487980486677888) {
  h_10(state, unused, out_7754487980486677888);
}
void pose_H_10(double *state, double *unused, double *out_7105941813732070269) {
  H_10(state, unused, out_7105941813732070269);
}
void pose_h_13(double *state, double *unused, double *out_1707365773633088351) {
  h_13(state, unused, out_1707365773633088351);
}
void pose_H_13(double *state, double *unused, double *out_7246721750783912977) {
  H_13(state, unused, out_7246721750783912977);
}
void pose_h_14(double *state, double *unused, double *out_7275573614946546347) {
  h_14(state, unused, out_7275573614946546347);
}
void pose_H_14(double *state, double *unused, double *out_6495754719776761249) {
  H_14(state, unused, out_6495754719776761249);
}
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
}

const EKF pose = {
  .name = "pose",
  .kinds = { 4, 10, 13, 14 },
  .feature_kinds = {  },
  .f_fun = pose_f_fun,
  .F_fun = pose_F_fun,
  .err_fun = pose_err_fun,
  .inv_err_fun = pose_inv_err_fun,
  .H_mod_fun = pose_H_mod_fun,
  .predict = pose_predict,
  .hs = {
    { 4, pose_h_4 },
    { 10, pose_h_10 },
    { 13, pose_h_13 },
    { 14, pose_h_14 },
  },
  .Hs = {
    { 4, pose_H_4 },
    { 10, pose_H_10 },
    { 13, pose_H_13 },
    { 14, pose_H_14 },
  },
  .updates = {
    { 4, pose_update_4 },
    { 10, pose_update_10 },
    { 13, pose_update_13 },
    { 14, pose_update_14 },
  },
  .Hes = {
  },
  .sets = {
  },
  .extra_routines = {
  },
};

ekf_lib_init(pose)
