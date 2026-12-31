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
void err_fun(double *nom_x, double *delta_x, double *out_2609966673767282062) {
   out_2609966673767282062[0] = delta_x[0] + nom_x[0];
   out_2609966673767282062[1] = delta_x[1] + nom_x[1];
   out_2609966673767282062[2] = delta_x[2] + nom_x[2];
   out_2609966673767282062[3] = delta_x[3] + nom_x[3];
   out_2609966673767282062[4] = delta_x[4] + nom_x[4];
   out_2609966673767282062[5] = delta_x[5] + nom_x[5];
   out_2609966673767282062[6] = delta_x[6] + nom_x[6];
   out_2609966673767282062[7] = delta_x[7] + nom_x[7];
   out_2609966673767282062[8] = delta_x[8] + nom_x[8];
   out_2609966673767282062[9] = delta_x[9] + nom_x[9];
   out_2609966673767282062[10] = delta_x[10] + nom_x[10];
   out_2609966673767282062[11] = delta_x[11] + nom_x[11];
   out_2609966673767282062[12] = delta_x[12] + nom_x[12];
   out_2609966673767282062[13] = delta_x[13] + nom_x[13];
   out_2609966673767282062[14] = delta_x[14] + nom_x[14];
   out_2609966673767282062[15] = delta_x[15] + nom_x[15];
   out_2609966673767282062[16] = delta_x[16] + nom_x[16];
   out_2609966673767282062[17] = delta_x[17] + nom_x[17];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_7508303392177348359) {
   out_7508303392177348359[0] = -nom_x[0] + true_x[0];
   out_7508303392177348359[1] = -nom_x[1] + true_x[1];
   out_7508303392177348359[2] = -nom_x[2] + true_x[2];
   out_7508303392177348359[3] = -nom_x[3] + true_x[3];
   out_7508303392177348359[4] = -nom_x[4] + true_x[4];
   out_7508303392177348359[5] = -nom_x[5] + true_x[5];
   out_7508303392177348359[6] = -nom_x[6] + true_x[6];
   out_7508303392177348359[7] = -nom_x[7] + true_x[7];
   out_7508303392177348359[8] = -nom_x[8] + true_x[8];
   out_7508303392177348359[9] = -nom_x[9] + true_x[9];
   out_7508303392177348359[10] = -nom_x[10] + true_x[10];
   out_7508303392177348359[11] = -nom_x[11] + true_x[11];
   out_7508303392177348359[12] = -nom_x[12] + true_x[12];
   out_7508303392177348359[13] = -nom_x[13] + true_x[13];
   out_7508303392177348359[14] = -nom_x[14] + true_x[14];
   out_7508303392177348359[15] = -nom_x[15] + true_x[15];
   out_7508303392177348359[16] = -nom_x[16] + true_x[16];
   out_7508303392177348359[17] = -nom_x[17] + true_x[17];
}
void H_mod_fun(double *state, double *out_4775969128390392214) {
   out_4775969128390392214[0] = 1.0;
   out_4775969128390392214[1] = 0.0;
   out_4775969128390392214[2] = 0.0;
   out_4775969128390392214[3] = 0.0;
   out_4775969128390392214[4] = 0.0;
   out_4775969128390392214[5] = 0.0;
   out_4775969128390392214[6] = 0.0;
   out_4775969128390392214[7] = 0.0;
   out_4775969128390392214[8] = 0.0;
   out_4775969128390392214[9] = 0.0;
   out_4775969128390392214[10] = 0.0;
   out_4775969128390392214[11] = 0.0;
   out_4775969128390392214[12] = 0.0;
   out_4775969128390392214[13] = 0.0;
   out_4775969128390392214[14] = 0.0;
   out_4775969128390392214[15] = 0.0;
   out_4775969128390392214[16] = 0.0;
   out_4775969128390392214[17] = 0.0;
   out_4775969128390392214[18] = 0.0;
   out_4775969128390392214[19] = 1.0;
   out_4775969128390392214[20] = 0.0;
   out_4775969128390392214[21] = 0.0;
   out_4775969128390392214[22] = 0.0;
   out_4775969128390392214[23] = 0.0;
   out_4775969128390392214[24] = 0.0;
   out_4775969128390392214[25] = 0.0;
   out_4775969128390392214[26] = 0.0;
   out_4775969128390392214[27] = 0.0;
   out_4775969128390392214[28] = 0.0;
   out_4775969128390392214[29] = 0.0;
   out_4775969128390392214[30] = 0.0;
   out_4775969128390392214[31] = 0.0;
   out_4775969128390392214[32] = 0.0;
   out_4775969128390392214[33] = 0.0;
   out_4775969128390392214[34] = 0.0;
   out_4775969128390392214[35] = 0.0;
   out_4775969128390392214[36] = 0.0;
   out_4775969128390392214[37] = 0.0;
   out_4775969128390392214[38] = 1.0;
   out_4775969128390392214[39] = 0.0;
   out_4775969128390392214[40] = 0.0;
   out_4775969128390392214[41] = 0.0;
   out_4775969128390392214[42] = 0.0;
   out_4775969128390392214[43] = 0.0;
   out_4775969128390392214[44] = 0.0;
   out_4775969128390392214[45] = 0.0;
   out_4775969128390392214[46] = 0.0;
   out_4775969128390392214[47] = 0.0;
   out_4775969128390392214[48] = 0.0;
   out_4775969128390392214[49] = 0.0;
   out_4775969128390392214[50] = 0.0;
   out_4775969128390392214[51] = 0.0;
   out_4775969128390392214[52] = 0.0;
   out_4775969128390392214[53] = 0.0;
   out_4775969128390392214[54] = 0.0;
   out_4775969128390392214[55] = 0.0;
   out_4775969128390392214[56] = 0.0;
   out_4775969128390392214[57] = 1.0;
   out_4775969128390392214[58] = 0.0;
   out_4775969128390392214[59] = 0.0;
   out_4775969128390392214[60] = 0.0;
   out_4775969128390392214[61] = 0.0;
   out_4775969128390392214[62] = 0.0;
   out_4775969128390392214[63] = 0.0;
   out_4775969128390392214[64] = 0.0;
   out_4775969128390392214[65] = 0.0;
   out_4775969128390392214[66] = 0.0;
   out_4775969128390392214[67] = 0.0;
   out_4775969128390392214[68] = 0.0;
   out_4775969128390392214[69] = 0.0;
   out_4775969128390392214[70] = 0.0;
   out_4775969128390392214[71] = 0.0;
   out_4775969128390392214[72] = 0.0;
   out_4775969128390392214[73] = 0.0;
   out_4775969128390392214[74] = 0.0;
   out_4775969128390392214[75] = 0.0;
   out_4775969128390392214[76] = 1.0;
   out_4775969128390392214[77] = 0.0;
   out_4775969128390392214[78] = 0.0;
   out_4775969128390392214[79] = 0.0;
   out_4775969128390392214[80] = 0.0;
   out_4775969128390392214[81] = 0.0;
   out_4775969128390392214[82] = 0.0;
   out_4775969128390392214[83] = 0.0;
   out_4775969128390392214[84] = 0.0;
   out_4775969128390392214[85] = 0.0;
   out_4775969128390392214[86] = 0.0;
   out_4775969128390392214[87] = 0.0;
   out_4775969128390392214[88] = 0.0;
   out_4775969128390392214[89] = 0.0;
   out_4775969128390392214[90] = 0.0;
   out_4775969128390392214[91] = 0.0;
   out_4775969128390392214[92] = 0.0;
   out_4775969128390392214[93] = 0.0;
   out_4775969128390392214[94] = 0.0;
   out_4775969128390392214[95] = 1.0;
   out_4775969128390392214[96] = 0.0;
   out_4775969128390392214[97] = 0.0;
   out_4775969128390392214[98] = 0.0;
   out_4775969128390392214[99] = 0.0;
   out_4775969128390392214[100] = 0.0;
   out_4775969128390392214[101] = 0.0;
   out_4775969128390392214[102] = 0.0;
   out_4775969128390392214[103] = 0.0;
   out_4775969128390392214[104] = 0.0;
   out_4775969128390392214[105] = 0.0;
   out_4775969128390392214[106] = 0.0;
   out_4775969128390392214[107] = 0.0;
   out_4775969128390392214[108] = 0.0;
   out_4775969128390392214[109] = 0.0;
   out_4775969128390392214[110] = 0.0;
   out_4775969128390392214[111] = 0.0;
   out_4775969128390392214[112] = 0.0;
   out_4775969128390392214[113] = 0.0;
   out_4775969128390392214[114] = 1.0;
   out_4775969128390392214[115] = 0.0;
   out_4775969128390392214[116] = 0.0;
   out_4775969128390392214[117] = 0.0;
   out_4775969128390392214[118] = 0.0;
   out_4775969128390392214[119] = 0.0;
   out_4775969128390392214[120] = 0.0;
   out_4775969128390392214[121] = 0.0;
   out_4775969128390392214[122] = 0.0;
   out_4775969128390392214[123] = 0.0;
   out_4775969128390392214[124] = 0.0;
   out_4775969128390392214[125] = 0.0;
   out_4775969128390392214[126] = 0.0;
   out_4775969128390392214[127] = 0.0;
   out_4775969128390392214[128] = 0.0;
   out_4775969128390392214[129] = 0.0;
   out_4775969128390392214[130] = 0.0;
   out_4775969128390392214[131] = 0.0;
   out_4775969128390392214[132] = 0.0;
   out_4775969128390392214[133] = 1.0;
   out_4775969128390392214[134] = 0.0;
   out_4775969128390392214[135] = 0.0;
   out_4775969128390392214[136] = 0.0;
   out_4775969128390392214[137] = 0.0;
   out_4775969128390392214[138] = 0.0;
   out_4775969128390392214[139] = 0.0;
   out_4775969128390392214[140] = 0.0;
   out_4775969128390392214[141] = 0.0;
   out_4775969128390392214[142] = 0.0;
   out_4775969128390392214[143] = 0.0;
   out_4775969128390392214[144] = 0.0;
   out_4775969128390392214[145] = 0.0;
   out_4775969128390392214[146] = 0.0;
   out_4775969128390392214[147] = 0.0;
   out_4775969128390392214[148] = 0.0;
   out_4775969128390392214[149] = 0.0;
   out_4775969128390392214[150] = 0.0;
   out_4775969128390392214[151] = 0.0;
   out_4775969128390392214[152] = 1.0;
   out_4775969128390392214[153] = 0.0;
   out_4775969128390392214[154] = 0.0;
   out_4775969128390392214[155] = 0.0;
   out_4775969128390392214[156] = 0.0;
   out_4775969128390392214[157] = 0.0;
   out_4775969128390392214[158] = 0.0;
   out_4775969128390392214[159] = 0.0;
   out_4775969128390392214[160] = 0.0;
   out_4775969128390392214[161] = 0.0;
   out_4775969128390392214[162] = 0.0;
   out_4775969128390392214[163] = 0.0;
   out_4775969128390392214[164] = 0.0;
   out_4775969128390392214[165] = 0.0;
   out_4775969128390392214[166] = 0.0;
   out_4775969128390392214[167] = 0.0;
   out_4775969128390392214[168] = 0.0;
   out_4775969128390392214[169] = 0.0;
   out_4775969128390392214[170] = 0.0;
   out_4775969128390392214[171] = 1.0;
   out_4775969128390392214[172] = 0.0;
   out_4775969128390392214[173] = 0.0;
   out_4775969128390392214[174] = 0.0;
   out_4775969128390392214[175] = 0.0;
   out_4775969128390392214[176] = 0.0;
   out_4775969128390392214[177] = 0.0;
   out_4775969128390392214[178] = 0.0;
   out_4775969128390392214[179] = 0.0;
   out_4775969128390392214[180] = 0.0;
   out_4775969128390392214[181] = 0.0;
   out_4775969128390392214[182] = 0.0;
   out_4775969128390392214[183] = 0.0;
   out_4775969128390392214[184] = 0.0;
   out_4775969128390392214[185] = 0.0;
   out_4775969128390392214[186] = 0.0;
   out_4775969128390392214[187] = 0.0;
   out_4775969128390392214[188] = 0.0;
   out_4775969128390392214[189] = 0.0;
   out_4775969128390392214[190] = 1.0;
   out_4775969128390392214[191] = 0.0;
   out_4775969128390392214[192] = 0.0;
   out_4775969128390392214[193] = 0.0;
   out_4775969128390392214[194] = 0.0;
   out_4775969128390392214[195] = 0.0;
   out_4775969128390392214[196] = 0.0;
   out_4775969128390392214[197] = 0.0;
   out_4775969128390392214[198] = 0.0;
   out_4775969128390392214[199] = 0.0;
   out_4775969128390392214[200] = 0.0;
   out_4775969128390392214[201] = 0.0;
   out_4775969128390392214[202] = 0.0;
   out_4775969128390392214[203] = 0.0;
   out_4775969128390392214[204] = 0.0;
   out_4775969128390392214[205] = 0.0;
   out_4775969128390392214[206] = 0.0;
   out_4775969128390392214[207] = 0.0;
   out_4775969128390392214[208] = 0.0;
   out_4775969128390392214[209] = 1.0;
   out_4775969128390392214[210] = 0.0;
   out_4775969128390392214[211] = 0.0;
   out_4775969128390392214[212] = 0.0;
   out_4775969128390392214[213] = 0.0;
   out_4775969128390392214[214] = 0.0;
   out_4775969128390392214[215] = 0.0;
   out_4775969128390392214[216] = 0.0;
   out_4775969128390392214[217] = 0.0;
   out_4775969128390392214[218] = 0.0;
   out_4775969128390392214[219] = 0.0;
   out_4775969128390392214[220] = 0.0;
   out_4775969128390392214[221] = 0.0;
   out_4775969128390392214[222] = 0.0;
   out_4775969128390392214[223] = 0.0;
   out_4775969128390392214[224] = 0.0;
   out_4775969128390392214[225] = 0.0;
   out_4775969128390392214[226] = 0.0;
   out_4775969128390392214[227] = 0.0;
   out_4775969128390392214[228] = 1.0;
   out_4775969128390392214[229] = 0.0;
   out_4775969128390392214[230] = 0.0;
   out_4775969128390392214[231] = 0.0;
   out_4775969128390392214[232] = 0.0;
   out_4775969128390392214[233] = 0.0;
   out_4775969128390392214[234] = 0.0;
   out_4775969128390392214[235] = 0.0;
   out_4775969128390392214[236] = 0.0;
   out_4775969128390392214[237] = 0.0;
   out_4775969128390392214[238] = 0.0;
   out_4775969128390392214[239] = 0.0;
   out_4775969128390392214[240] = 0.0;
   out_4775969128390392214[241] = 0.0;
   out_4775969128390392214[242] = 0.0;
   out_4775969128390392214[243] = 0.0;
   out_4775969128390392214[244] = 0.0;
   out_4775969128390392214[245] = 0.0;
   out_4775969128390392214[246] = 0.0;
   out_4775969128390392214[247] = 1.0;
   out_4775969128390392214[248] = 0.0;
   out_4775969128390392214[249] = 0.0;
   out_4775969128390392214[250] = 0.0;
   out_4775969128390392214[251] = 0.0;
   out_4775969128390392214[252] = 0.0;
   out_4775969128390392214[253] = 0.0;
   out_4775969128390392214[254] = 0.0;
   out_4775969128390392214[255] = 0.0;
   out_4775969128390392214[256] = 0.0;
   out_4775969128390392214[257] = 0.0;
   out_4775969128390392214[258] = 0.0;
   out_4775969128390392214[259] = 0.0;
   out_4775969128390392214[260] = 0.0;
   out_4775969128390392214[261] = 0.0;
   out_4775969128390392214[262] = 0.0;
   out_4775969128390392214[263] = 0.0;
   out_4775969128390392214[264] = 0.0;
   out_4775969128390392214[265] = 0.0;
   out_4775969128390392214[266] = 1.0;
   out_4775969128390392214[267] = 0.0;
   out_4775969128390392214[268] = 0.0;
   out_4775969128390392214[269] = 0.0;
   out_4775969128390392214[270] = 0.0;
   out_4775969128390392214[271] = 0.0;
   out_4775969128390392214[272] = 0.0;
   out_4775969128390392214[273] = 0.0;
   out_4775969128390392214[274] = 0.0;
   out_4775969128390392214[275] = 0.0;
   out_4775969128390392214[276] = 0.0;
   out_4775969128390392214[277] = 0.0;
   out_4775969128390392214[278] = 0.0;
   out_4775969128390392214[279] = 0.0;
   out_4775969128390392214[280] = 0.0;
   out_4775969128390392214[281] = 0.0;
   out_4775969128390392214[282] = 0.0;
   out_4775969128390392214[283] = 0.0;
   out_4775969128390392214[284] = 0.0;
   out_4775969128390392214[285] = 1.0;
   out_4775969128390392214[286] = 0.0;
   out_4775969128390392214[287] = 0.0;
   out_4775969128390392214[288] = 0.0;
   out_4775969128390392214[289] = 0.0;
   out_4775969128390392214[290] = 0.0;
   out_4775969128390392214[291] = 0.0;
   out_4775969128390392214[292] = 0.0;
   out_4775969128390392214[293] = 0.0;
   out_4775969128390392214[294] = 0.0;
   out_4775969128390392214[295] = 0.0;
   out_4775969128390392214[296] = 0.0;
   out_4775969128390392214[297] = 0.0;
   out_4775969128390392214[298] = 0.0;
   out_4775969128390392214[299] = 0.0;
   out_4775969128390392214[300] = 0.0;
   out_4775969128390392214[301] = 0.0;
   out_4775969128390392214[302] = 0.0;
   out_4775969128390392214[303] = 0.0;
   out_4775969128390392214[304] = 1.0;
   out_4775969128390392214[305] = 0.0;
   out_4775969128390392214[306] = 0.0;
   out_4775969128390392214[307] = 0.0;
   out_4775969128390392214[308] = 0.0;
   out_4775969128390392214[309] = 0.0;
   out_4775969128390392214[310] = 0.0;
   out_4775969128390392214[311] = 0.0;
   out_4775969128390392214[312] = 0.0;
   out_4775969128390392214[313] = 0.0;
   out_4775969128390392214[314] = 0.0;
   out_4775969128390392214[315] = 0.0;
   out_4775969128390392214[316] = 0.0;
   out_4775969128390392214[317] = 0.0;
   out_4775969128390392214[318] = 0.0;
   out_4775969128390392214[319] = 0.0;
   out_4775969128390392214[320] = 0.0;
   out_4775969128390392214[321] = 0.0;
   out_4775969128390392214[322] = 0.0;
   out_4775969128390392214[323] = 1.0;
}
void f_fun(double *state, double dt, double *out_2884598594574041275) {
   out_2884598594574041275[0] = atan2((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), -(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]));
   out_2884598594574041275[1] = asin(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]));
   out_2884598594574041275[2] = atan2(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), -(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]));
   out_2884598594574041275[3] = dt*state[12] + state[3];
   out_2884598594574041275[4] = dt*state[13] + state[4];
   out_2884598594574041275[5] = dt*state[14] + state[5];
   out_2884598594574041275[6] = state[6];
   out_2884598594574041275[7] = state[7];
   out_2884598594574041275[8] = state[8];
   out_2884598594574041275[9] = state[9];
   out_2884598594574041275[10] = state[10];
   out_2884598594574041275[11] = state[11];
   out_2884598594574041275[12] = state[12];
   out_2884598594574041275[13] = state[13];
   out_2884598594574041275[14] = state[14];
   out_2884598594574041275[15] = state[15];
   out_2884598594574041275[16] = state[16];
   out_2884598594574041275[17] = state[17];
}
void F_fun(double *state, double dt, double *out_2807545809632857919) {
   out_2807545809632857919[0] = ((-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*cos(state[0])*cos(state[1]) - sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*cos(state[0])*cos(state[1]) - sin(dt*state[6])*sin(state[0])*cos(dt*state[7])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_2807545809632857919[1] = ((-sin(dt*state[6])*sin(dt*state[8]) - sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*cos(state[1]) - (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*sin(state[1]) - sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(state[0]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*sin(state[1]) + (-sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) + sin(dt*state[8])*cos(dt*state[6]))*cos(state[1]) - sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(state[0]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_2807545809632857919[2] = 0;
   out_2807545809632857919[3] = 0;
   out_2807545809632857919[4] = 0;
   out_2807545809632857919[5] = 0;
   out_2807545809632857919[6] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(dt*cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) - dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_2807545809632857919[7] = (-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[6])*sin(dt*state[7])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[6])*sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) - dt*sin(dt*state[6])*sin(state[1])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + (-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))*(-dt*sin(dt*state[7])*cos(dt*state[6])*cos(state[0])*cos(state[1]) + dt*sin(dt*state[8])*sin(state[0])*cos(dt*state[6])*cos(dt*state[7])*cos(state[1]) - dt*sin(state[1])*cos(dt*state[6])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_2807545809632857919[8] = ((dt*sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + dt*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (dt*sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]))*(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2)) + ((dt*sin(dt*state[6])*sin(dt*state[8]) + dt*sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (-dt*sin(dt*state[6])*cos(dt*state[8]) + dt*sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]))*(-(sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) + (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) - sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/(pow(-(sin(dt*state[6])*sin(dt*state[8]) + sin(dt*state[7])*cos(dt*state[6])*cos(dt*state[8]))*sin(state[1]) + (-sin(dt*state[6])*cos(dt*state[8]) + sin(dt*state[7])*sin(dt*state[8])*cos(dt*state[6]))*sin(state[0])*cos(state[1]) + cos(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2) + pow((sin(dt*state[6])*sin(dt*state[7])*sin(dt*state[8]) + cos(dt*state[6])*cos(dt*state[8]))*sin(state[0])*cos(state[1]) - (sin(dt*state[6])*sin(dt*state[7])*cos(dt*state[8]) - sin(dt*state[8])*cos(dt*state[6]))*sin(state[1]) + sin(dt*state[6])*cos(dt*state[7])*cos(state[0])*cos(state[1]), 2));
   out_2807545809632857919[9] = 0;
   out_2807545809632857919[10] = 0;
   out_2807545809632857919[11] = 0;
   out_2807545809632857919[12] = 0;
   out_2807545809632857919[13] = 0;
   out_2807545809632857919[14] = 0;
   out_2807545809632857919[15] = 0;
   out_2807545809632857919[16] = 0;
   out_2807545809632857919[17] = 0;
   out_2807545809632857919[18] = (-sin(dt*state[7])*sin(state[0])*cos(state[1]) - sin(dt*state[8])*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_2807545809632857919[19] = (-sin(dt*state[7])*sin(state[1])*cos(state[0]) + sin(dt*state[8])*sin(state[0])*sin(state[1])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_2807545809632857919[20] = 0;
   out_2807545809632857919[21] = 0;
   out_2807545809632857919[22] = 0;
   out_2807545809632857919[23] = 0;
   out_2807545809632857919[24] = 0;
   out_2807545809632857919[25] = (dt*sin(dt*state[7])*sin(dt*state[8])*sin(state[0])*cos(state[1]) - dt*sin(dt*state[7])*sin(state[1])*cos(dt*state[8]) + dt*cos(dt*state[7])*cos(state[0])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_2807545809632857919[26] = (-dt*sin(dt*state[8])*sin(state[1])*cos(dt*state[7]) - dt*sin(state[0])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/sqrt(1 - pow(sin(dt*state[7])*cos(state[0])*cos(state[1]) - sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1]) + sin(state[1])*cos(dt*state[7])*cos(dt*state[8]), 2));
   out_2807545809632857919[27] = 0;
   out_2807545809632857919[28] = 0;
   out_2807545809632857919[29] = 0;
   out_2807545809632857919[30] = 0;
   out_2807545809632857919[31] = 0;
   out_2807545809632857919[32] = 0;
   out_2807545809632857919[33] = 0;
   out_2807545809632857919[34] = 0;
   out_2807545809632857919[35] = 0;
   out_2807545809632857919[36] = ((sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_2807545809632857919[37] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-sin(dt*state[7])*sin(state[2])*cos(state[0])*cos(state[1]) + sin(dt*state[8])*sin(state[0])*sin(state[2])*cos(dt*state[7])*cos(state[1]) - sin(state[1])*sin(state[2])*cos(dt*state[7])*cos(dt*state[8]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(-sin(dt*state[7])*cos(state[0])*cos(state[1])*cos(state[2]) + sin(dt*state[8])*sin(state[0])*cos(dt*state[7])*cos(state[1])*cos(state[2]) - sin(state[1])*cos(dt*state[7])*cos(dt*state[8])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_2807545809632857919[38] = ((-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (-sin(state[0])*sin(state[1])*sin(state[2]) - cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_2807545809632857919[39] = 0;
   out_2807545809632857919[40] = 0;
   out_2807545809632857919[41] = 0;
   out_2807545809632857919[42] = 0;
   out_2807545809632857919[43] = (-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))*(dt*(sin(state[0])*cos(state[2]) - sin(state[1])*sin(state[2])*cos(state[0]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*sin(state[2])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + ((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))*(dt*(-sin(state[0])*sin(state[2]) - sin(state[1])*cos(state[0])*cos(state[2]))*cos(dt*state[7]) - dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[7])*sin(dt*state[8]) - dt*sin(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_2807545809632857919[44] = (dt*(sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*sin(state[2])*cos(dt*state[7])*cos(state[1]))*(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2)) + (dt*(sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*cos(dt*state[7])*cos(dt*state[8]) - dt*sin(dt*state[8])*cos(dt*state[7])*cos(state[1])*cos(state[2]))*((-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) - (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) - sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]))/(pow(-(sin(state[0])*sin(state[2]) + sin(state[1])*cos(state[0])*cos(state[2]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*cos(state[2]) - sin(state[2])*cos(state[0]))*sin(dt*state[8])*cos(dt*state[7]) + cos(dt*state[7])*cos(dt*state[8])*cos(state[1])*cos(state[2]), 2) + pow(-(-sin(state[0])*cos(state[2]) + sin(state[1])*sin(state[2])*cos(state[0]))*sin(dt*state[7]) + (sin(state[0])*sin(state[1])*sin(state[2]) + cos(state[0])*cos(state[2]))*sin(dt*state[8])*cos(dt*state[7]) + sin(state[2])*cos(dt*state[7])*cos(dt*state[8])*cos(state[1]), 2));
   out_2807545809632857919[45] = 0;
   out_2807545809632857919[46] = 0;
   out_2807545809632857919[47] = 0;
   out_2807545809632857919[48] = 0;
   out_2807545809632857919[49] = 0;
   out_2807545809632857919[50] = 0;
   out_2807545809632857919[51] = 0;
   out_2807545809632857919[52] = 0;
   out_2807545809632857919[53] = 0;
   out_2807545809632857919[54] = 0;
   out_2807545809632857919[55] = 0;
   out_2807545809632857919[56] = 0;
   out_2807545809632857919[57] = 1;
   out_2807545809632857919[58] = 0;
   out_2807545809632857919[59] = 0;
   out_2807545809632857919[60] = 0;
   out_2807545809632857919[61] = 0;
   out_2807545809632857919[62] = 0;
   out_2807545809632857919[63] = 0;
   out_2807545809632857919[64] = 0;
   out_2807545809632857919[65] = 0;
   out_2807545809632857919[66] = dt;
   out_2807545809632857919[67] = 0;
   out_2807545809632857919[68] = 0;
   out_2807545809632857919[69] = 0;
   out_2807545809632857919[70] = 0;
   out_2807545809632857919[71] = 0;
   out_2807545809632857919[72] = 0;
   out_2807545809632857919[73] = 0;
   out_2807545809632857919[74] = 0;
   out_2807545809632857919[75] = 0;
   out_2807545809632857919[76] = 1;
   out_2807545809632857919[77] = 0;
   out_2807545809632857919[78] = 0;
   out_2807545809632857919[79] = 0;
   out_2807545809632857919[80] = 0;
   out_2807545809632857919[81] = 0;
   out_2807545809632857919[82] = 0;
   out_2807545809632857919[83] = 0;
   out_2807545809632857919[84] = 0;
   out_2807545809632857919[85] = dt;
   out_2807545809632857919[86] = 0;
   out_2807545809632857919[87] = 0;
   out_2807545809632857919[88] = 0;
   out_2807545809632857919[89] = 0;
   out_2807545809632857919[90] = 0;
   out_2807545809632857919[91] = 0;
   out_2807545809632857919[92] = 0;
   out_2807545809632857919[93] = 0;
   out_2807545809632857919[94] = 0;
   out_2807545809632857919[95] = 1;
   out_2807545809632857919[96] = 0;
   out_2807545809632857919[97] = 0;
   out_2807545809632857919[98] = 0;
   out_2807545809632857919[99] = 0;
   out_2807545809632857919[100] = 0;
   out_2807545809632857919[101] = 0;
   out_2807545809632857919[102] = 0;
   out_2807545809632857919[103] = 0;
   out_2807545809632857919[104] = dt;
   out_2807545809632857919[105] = 0;
   out_2807545809632857919[106] = 0;
   out_2807545809632857919[107] = 0;
   out_2807545809632857919[108] = 0;
   out_2807545809632857919[109] = 0;
   out_2807545809632857919[110] = 0;
   out_2807545809632857919[111] = 0;
   out_2807545809632857919[112] = 0;
   out_2807545809632857919[113] = 0;
   out_2807545809632857919[114] = 1;
   out_2807545809632857919[115] = 0;
   out_2807545809632857919[116] = 0;
   out_2807545809632857919[117] = 0;
   out_2807545809632857919[118] = 0;
   out_2807545809632857919[119] = 0;
   out_2807545809632857919[120] = 0;
   out_2807545809632857919[121] = 0;
   out_2807545809632857919[122] = 0;
   out_2807545809632857919[123] = 0;
   out_2807545809632857919[124] = 0;
   out_2807545809632857919[125] = 0;
   out_2807545809632857919[126] = 0;
   out_2807545809632857919[127] = 0;
   out_2807545809632857919[128] = 0;
   out_2807545809632857919[129] = 0;
   out_2807545809632857919[130] = 0;
   out_2807545809632857919[131] = 0;
   out_2807545809632857919[132] = 0;
   out_2807545809632857919[133] = 1;
   out_2807545809632857919[134] = 0;
   out_2807545809632857919[135] = 0;
   out_2807545809632857919[136] = 0;
   out_2807545809632857919[137] = 0;
   out_2807545809632857919[138] = 0;
   out_2807545809632857919[139] = 0;
   out_2807545809632857919[140] = 0;
   out_2807545809632857919[141] = 0;
   out_2807545809632857919[142] = 0;
   out_2807545809632857919[143] = 0;
   out_2807545809632857919[144] = 0;
   out_2807545809632857919[145] = 0;
   out_2807545809632857919[146] = 0;
   out_2807545809632857919[147] = 0;
   out_2807545809632857919[148] = 0;
   out_2807545809632857919[149] = 0;
   out_2807545809632857919[150] = 0;
   out_2807545809632857919[151] = 0;
   out_2807545809632857919[152] = 1;
   out_2807545809632857919[153] = 0;
   out_2807545809632857919[154] = 0;
   out_2807545809632857919[155] = 0;
   out_2807545809632857919[156] = 0;
   out_2807545809632857919[157] = 0;
   out_2807545809632857919[158] = 0;
   out_2807545809632857919[159] = 0;
   out_2807545809632857919[160] = 0;
   out_2807545809632857919[161] = 0;
   out_2807545809632857919[162] = 0;
   out_2807545809632857919[163] = 0;
   out_2807545809632857919[164] = 0;
   out_2807545809632857919[165] = 0;
   out_2807545809632857919[166] = 0;
   out_2807545809632857919[167] = 0;
   out_2807545809632857919[168] = 0;
   out_2807545809632857919[169] = 0;
   out_2807545809632857919[170] = 0;
   out_2807545809632857919[171] = 1;
   out_2807545809632857919[172] = 0;
   out_2807545809632857919[173] = 0;
   out_2807545809632857919[174] = 0;
   out_2807545809632857919[175] = 0;
   out_2807545809632857919[176] = 0;
   out_2807545809632857919[177] = 0;
   out_2807545809632857919[178] = 0;
   out_2807545809632857919[179] = 0;
   out_2807545809632857919[180] = 0;
   out_2807545809632857919[181] = 0;
   out_2807545809632857919[182] = 0;
   out_2807545809632857919[183] = 0;
   out_2807545809632857919[184] = 0;
   out_2807545809632857919[185] = 0;
   out_2807545809632857919[186] = 0;
   out_2807545809632857919[187] = 0;
   out_2807545809632857919[188] = 0;
   out_2807545809632857919[189] = 0;
   out_2807545809632857919[190] = 1;
   out_2807545809632857919[191] = 0;
   out_2807545809632857919[192] = 0;
   out_2807545809632857919[193] = 0;
   out_2807545809632857919[194] = 0;
   out_2807545809632857919[195] = 0;
   out_2807545809632857919[196] = 0;
   out_2807545809632857919[197] = 0;
   out_2807545809632857919[198] = 0;
   out_2807545809632857919[199] = 0;
   out_2807545809632857919[200] = 0;
   out_2807545809632857919[201] = 0;
   out_2807545809632857919[202] = 0;
   out_2807545809632857919[203] = 0;
   out_2807545809632857919[204] = 0;
   out_2807545809632857919[205] = 0;
   out_2807545809632857919[206] = 0;
   out_2807545809632857919[207] = 0;
   out_2807545809632857919[208] = 0;
   out_2807545809632857919[209] = 1;
   out_2807545809632857919[210] = 0;
   out_2807545809632857919[211] = 0;
   out_2807545809632857919[212] = 0;
   out_2807545809632857919[213] = 0;
   out_2807545809632857919[214] = 0;
   out_2807545809632857919[215] = 0;
   out_2807545809632857919[216] = 0;
   out_2807545809632857919[217] = 0;
   out_2807545809632857919[218] = 0;
   out_2807545809632857919[219] = 0;
   out_2807545809632857919[220] = 0;
   out_2807545809632857919[221] = 0;
   out_2807545809632857919[222] = 0;
   out_2807545809632857919[223] = 0;
   out_2807545809632857919[224] = 0;
   out_2807545809632857919[225] = 0;
   out_2807545809632857919[226] = 0;
   out_2807545809632857919[227] = 0;
   out_2807545809632857919[228] = 1;
   out_2807545809632857919[229] = 0;
   out_2807545809632857919[230] = 0;
   out_2807545809632857919[231] = 0;
   out_2807545809632857919[232] = 0;
   out_2807545809632857919[233] = 0;
   out_2807545809632857919[234] = 0;
   out_2807545809632857919[235] = 0;
   out_2807545809632857919[236] = 0;
   out_2807545809632857919[237] = 0;
   out_2807545809632857919[238] = 0;
   out_2807545809632857919[239] = 0;
   out_2807545809632857919[240] = 0;
   out_2807545809632857919[241] = 0;
   out_2807545809632857919[242] = 0;
   out_2807545809632857919[243] = 0;
   out_2807545809632857919[244] = 0;
   out_2807545809632857919[245] = 0;
   out_2807545809632857919[246] = 0;
   out_2807545809632857919[247] = 1;
   out_2807545809632857919[248] = 0;
   out_2807545809632857919[249] = 0;
   out_2807545809632857919[250] = 0;
   out_2807545809632857919[251] = 0;
   out_2807545809632857919[252] = 0;
   out_2807545809632857919[253] = 0;
   out_2807545809632857919[254] = 0;
   out_2807545809632857919[255] = 0;
   out_2807545809632857919[256] = 0;
   out_2807545809632857919[257] = 0;
   out_2807545809632857919[258] = 0;
   out_2807545809632857919[259] = 0;
   out_2807545809632857919[260] = 0;
   out_2807545809632857919[261] = 0;
   out_2807545809632857919[262] = 0;
   out_2807545809632857919[263] = 0;
   out_2807545809632857919[264] = 0;
   out_2807545809632857919[265] = 0;
   out_2807545809632857919[266] = 1;
   out_2807545809632857919[267] = 0;
   out_2807545809632857919[268] = 0;
   out_2807545809632857919[269] = 0;
   out_2807545809632857919[270] = 0;
   out_2807545809632857919[271] = 0;
   out_2807545809632857919[272] = 0;
   out_2807545809632857919[273] = 0;
   out_2807545809632857919[274] = 0;
   out_2807545809632857919[275] = 0;
   out_2807545809632857919[276] = 0;
   out_2807545809632857919[277] = 0;
   out_2807545809632857919[278] = 0;
   out_2807545809632857919[279] = 0;
   out_2807545809632857919[280] = 0;
   out_2807545809632857919[281] = 0;
   out_2807545809632857919[282] = 0;
   out_2807545809632857919[283] = 0;
   out_2807545809632857919[284] = 0;
   out_2807545809632857919[285] = 1;
   out_2807545809632857919[286] = 0;
   out_2807545809632857919[287] = 0;
   out_2807545809632857919[288] = 0;
   out_2807545809632857919[289] = 0;
   out_2807545809632857919[290] = 0;
   out_2807545809632857919[291] = 0;
   out_2807545809632857919[292] = 0;
   out_2807545809632857919[293] = 0;
   out_2807545809632857919[294] = 0;
   out_2807545809632857919[295] = 0;
   out_2807545809632857919[296] = 0;
   out_2807545809632857919[297] = 0;
   out_2807545809632857919[298] = 0;
   out_2807545809632857919[299] = 0;
   out_2807545809632857919[300] = 0;
   out_2807545809632857919[301] = 0;
   out_2807545809632857919[302] = 0;
   out_2807545809632857919[303] = 0;
   out_2807545809632857919[304] = 1;
   out_2807545809632857919[305] = 0;
   out_2807545809632857919[306] = 0;
   out_2807545809632857919[307] = 0;
   out_2807545809632857919[308] = 0;
   out_2807545809632857919[309] = 0;
   out_2807545809632857919[310] = 0;
   out_2807545809632857919[311] = 0;
   out_2807545809632857919[312] = 0;
   out_2807545809632857919[313] = 0;
   out_2807545809632857919[314] = 0;
   out_2807545809632857919[315] = 0;
   out_2807545809632857919[316] = 0;
   out_2807545809632857919[317] = 0;
   out_2807545809632857919[318] = 0;
   out_2807545809632857919[319] = 0;
   out_2807545809632857919[320] = 0;
   out_2807545809632857919[321] = 0;
   out_2807545809632857919[322] = 0;
   out_2807545809632857919[323] = 1;
}
void h_4(double *state, double *unused, double *out_7891836014386280533) {
   out_7891836014386280533[0] = state[6] + state[9];
   out_7891836014386280533[1] = state[7] + state[10];
   out_7891836014386280533[2] = state[8] + state[11];
}
void H_4(double *state, double *unused, double *out_4168392537667429128) {
   out_4168392537667429128[0] = 0;
   out_4168392537667429128[1] = 0;
   out_4168392537667429128[2] = 0;
   out_4168392537667429128[3] = 0;
   out_4168392537667429128[4] = 0;
   out_4168392537667429128[5] = 0;
   out_4168392537667429128[6] = 1;
   out_4168392537667429128[7] = 0;
   out_4168392537667429128[8] = 0;
   out_4168392537667429128[9] = 1;
   out_4168392537667429128[10] = 0;
   out_4168392537667429128[11] = 0;
   out_4168392537667429128[12] = 0;
   out_4168392537667429128[13] = 0;
   out_4168392537667429128[14] = 0;
   out_4168392537667429128[15] = 0;
   out_4168392537667429128[16] = 0;
   out_4168392537667429128[17] = 0;
   out_4168392537667429128[18] = 0;
   out_4168392537667429128[19] = 0;
   out_4168392537667429128[20] = 0;
   out_4168392537667429128[21] = 0;
   out_4168392537667429128[22] = 0;
   out_4168392537667429128[23] = 0;
   out_4168392537667429128[24] = 0;
   out_4168392537667429128[25] = 1;
   out_4168392537667429128[26] = 0;
   out_4168392537667429128[27] = 0;
   out_4168392537667429128[28] = 1;
   out_4168392537667429128[29] = 0;
   out_4168392537667429128[30] = 0;
   out_4168392537667429128[31] = 0;
   out_4168392537667429128[32] = 0;
   out_4168392537667429128[33] = 0;
   out_4168392537667429128[34] = 0;
   out_4168392537667429128[35] = 0;
   out_4168392537667429128[36] = 0;
   out_4168392537667429128[37] = 0;
   out_4168392537667429128[38] = 0;
   out_4168392537667429128[39] = 0;
   out_4168392537667429128[40] = 0;
   out_4168392537667429128[41] = 0;
   out_4168392537667429128[42] = 0;
   out_4168392537667429128[43] = 0;
   out_4168392537667429128[44] = 1;
   out_4168392537667429128[45] = 0;
   out_4168392537667429128[46] = 0;
   out_4168392537667429128[47] = 1;
   out_4168392537667429128[48] = 0;
   out_4168392537667429128[49] = 0;
   out_4168392537667429128[50] = 0;
   out_4168392537667429128[51] = 0;
   out_4168392537667429128[52] = 0;
   out_4168392537667429128[53] = 0;
}
void h_10(double *state, double *unused, double *out_2167011199429546167) {
   out_2167011199429546167[0] = 9.8100000000000005*sin(state[1]) - state[4]*state[8] + state[5]*state[7] + state[12] + state[15];
   out_2167011199429546167[1] = -9.8100000000000005*sin(state[0])*cos(state[1]) + state[3]*state[8] - state[5]*state[6] + state[13] + state[16];
   out_2167011199429546167[2] = -9.8100000000000005*cos(state[0])*cos(state[1]) - state[3]*state[7] + state[4]*state[6] + state[14] + state[17];
}
void H_10(double *state, double *unused, double *out_1658118238152752437) {
   out_1658118238152752437[0] = 0;
   out_1658118238152752437[1] = 9.8100000000000005*cos(state[1]);
   out_1658118238152752437[2] = 0;
   out_1658118238152752437[3] = 0;
   out_1658118238152752437[4] = -state[8];
   out_1658118238152752437[5] = state[7];
   out_1658118238152752437[6] = 0;
   out_1658118238152752437[7] = state[5];
   out_1658118238152752437[8] = -state[4];
   out_1658118238152752437[9] = 0;
   out_1658118238152752437[10] = 0;
   out_1658118238152752437[11] = 0;
   out_1658118238152752437[12] = 1;
   out_1658118238152752437[13] = 0;
   out_1658118238152752437[14] = 0;
   out_1658118238152752437[15] = 1;
   out_1658118238152752437[16] = 0;
   out_1658118238152752437[17] = 0;
   out_1658118238152752437[18] = -9.8100000000000005*cos(state[0])*cos(state[1]);
   out_1658118238152752437[19] = 9.8100000000000005*sin(state[0])*sin(state[1]);
   out_1658118238152752437[20] = 0;
   out_1658118238152752437[21] = state[8];
   out_1658118238152752437[22] = 0;
   out_1658118238152752437[23] = -state[6];
   out_1658118238152752437[24] = -state[5];
   out_1658118238152752437[25] = 0;
   out_1658118238152752437[26] = state[3];
   out_1658118238152752437[27] = 0;
   out_1658118238152752437[28] = 0;
   out_1658118238152752437[29] = 0;
   out_1658118238152752437[30] = 0;
   out_1658118238152752437[31] = 1;
   out_1658118238152752437[32] = 0;
   out_1658118238152752437[33] = 0;
   out_1658118238152752437[34] = 1;
   out_1658118238152752437[35] = 0;
   out_1658118238152752437[36] = 9.8100000000000005*sin(state[0])*cos(state[1]);
   out_1658118238152752437[37] = 9.8100000000000005*sin(state[1])*cos(state[0]);
   out_1658118238152752437[38] = 0;
   out_1658118238152752437[39] = -state[7];
   out_1658118238152752437[40] = state[6];
   out_1658118238152752437[41] = 0;
   out_1658118238152752437[42] = state[4];
   out_1658118238152752437[43] = -state[3];
   out_1658118238152752437[44] = 0;
   out_1658118238152752437[45] = 0;
   out_1658118238152752437[46] = 0;
   out_1658118238152752437[47] = 0;
   out_1658118238152752437[48] = 0;
   out_1658118238152752437[49] = 0;
   out_1658118238152752437[50] = 1;
   out_1658118238152752437[51] = 0;
   out_1658118238152752437[52] = 0;
   out_1658118238152752437[53] = 1;
}
void h_13(double *state, double *unused, double *out_5830852475791796750) {
   out_5830852475791796750[0] = state[3];
   out_5830852475791796750[1] = state[4];
   out_5830852475791796750[2] = state[5];
}
void H_13(double *state, double *unused, double *out_956118712335096327) {
   out_956118712335096327[0] = 0;
   out_956118712335096327[1] = 0;
   out_956118712335096327[2] = 0;
   out_956118712335096327[3] = 1;
   out_956118712335096327[4] = 0;
   out_956118712335096327[5] = 0;
   out_956118712335096327[6] = 0;
   out_956118712335096327[7] = 0;
   out_956118712335096327[8] = 0;
   out_956118712335096327[9] = 0;
   out_956118712335096327[10] = 0;
   out_956118712335096327[11] = 0;
   out_956118712335096327[12] = 0;
   out_956118712335096327[13] = 0;
   out_956118712335096327[14] = 0;
   out_956118712335096327[15] = 0;
   out_956118712335096327[16] = 0;
   out_956118712335096327[17] = 0;
   out_956118712335096327[18] = 0;
   out_956118712335096327[19] = 0;
   out_956118712335096327[20] = 0;
   out_956118712335096327[21] = 0;
   out_956118712335096327[22] = 1;
   out_956118712335096327[23] = 0;
   out_956118712335096327[24] = 0;
   out_956118712335096327[25] = 0;
   out_956118712335096327[26] = 0;
   out_956118712335096327[27] = 0;
   out_956118712335096327[28] = 0;
   out_956118712335096327[29] = 0;
   out_956118712335096327[30] = 0;
   out_956118712335096327[31] = 0;
   out_956118712335096327[32] = 0;
   out_956118712335096327[33] = 0;
   out_956118712335096327[34] = 0;
   out_956118712335096327[35] = 0;
   out_956118712335096327[36] = 0;
   out_956118712335096327[37] = 0;
   out_956118712335096327[38] = 0;
   out_956118712335096327[39] = 0;
   out_956118712335096327[40] = 0;
   out_956118712335096327[41] = 1;
   out_956118712335096327[42] = 0;
   out_956118712335096327[43] = 0;
   out_956118712335096327[44] = 0;
   out_956118712335096327[45] = 0;
   out_956118712335096327[46] = 0;
   out_956118712335096327[47] = 0;
   out_956118712335096327[48] = 0;
   out_956118712335096327[49] = 0;
   out_956118712335096327[50] = 0;
   out_956118712335096327[51] = 0;
   out_956118712335096327[52] = 0;
   out_956118712335096327[53] = 0;
}
void h_14(double *state, double *unused, double *out_2901505810545585265) {
   out_2901505810545585265[0] = state[6];
   out_2901505810545585265[1] = state[7];
   out_2901505810545585265[2] = state[8];
}
void H_14(double *state, double *unused, double *out_205151681327944599) {
   out_205151681327944599[0] = 0;
   out_205151681327944599[1] = 0;
   out_205151681327944599[2] = 0;
   out_205151681327944599[3] = 0;
   out_205151681327944599[4] = 0;
   out_205151681327944599[5] = 0;
   out_205151681327944599[6] = 1;
   out_205151681327944599[7] = 0;
   out_205151681327944599[8] = 0;
   out_205151681327944599[9] = 0;
   out_205151681327944599[10] = 0;
   out_205151681327944599[11] = 0;
   out_205151681327944599[12] = 0;
   out_205151681327944599[13] = 0;
   out_205151681327944599[14] = 0;
   out_205151681327944599[15] = 0;
   out_205151681327944599[16] = 0;
   out_205151681327944599[17] = 0;
   out_205151681327944599[18] = 0;
   out_205151681327944599[19] = 0;
   out_205151681327944599[20] = 0;
   out_205151681327944599[21] = 0;
   out_205151681327944599[22] = 0;
   out_205151681327944599[23] = 0;
   out_205151681327944599[24] = 0;
   out_205151681327944599[25] = 1;
   out_205151681327944599[26] = 0;
   out_205151681327944599[27] = 0;
   out_205151681327944599[28] = 0;
   out_205151681327944599[29] = 0;
   out_205151681327944599[30] = 0;
   out_205151681327944599[31] = 0;
   out_205151681327944599[32] = 0;
   out_205151681327944599[33] = 0;
   out_205151681327944599[34] = 0;
   out_205151681327944599[35] = 0;
   out_205151681327944599[36] = 0;
   out_205151681327944599[37] = 0;
   out_205151681327944599[38] = 0;
   out_205151681327944599[39] = 0;
   out_205151681327944599[40] = 0;
   out_205151681327944599[41] = 0;
   out_205151681327944599[42] = 0;
   out_205151681327944599[43] = 0;
   out_205151681327944599[44] = 1;
   out_205151681327944599[45] = 0;
   out_205151681327944599[46] = 0;
   out_205151681327944599[47] = 0;
   out_205151681327944599[48] = 0;
   out_205151681327944599[49] = 0;
   out_205151681327944599[50] = 0;
   out_205151681327944599[51] = 0;
   out_205151681327944599[52] = 0;
   out_205151681327944599[53] = 0;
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
void pose_err_fun(double *nom_x, double *delta_x, double *out_2609966673767282062) {
  err_fun(nom_x, delta_x, out_2609966673767282062);
}
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_7508303392177348359) {
  inv_err_fun(nom_x, true_x, out_7508303392177348359);
}
void pose_H_mod_fun(double *state, double *out_4775969128390392214) {
  H_mod_fun(state, out_4775969128390392214);
}
void pose_f_fun(double *state, double dt, double *out_2884598594574041275) {
  f_fun(state,  dt, out_2884598594574041275);
}
void pose_F_fun(double *state, double dt, double *out_2807545809632857919) {
  F_fun(state,  dt, out_2807545809632857919);
}
void pose_h_4(double *state, double *unused, double *out_7891836014386280533) {
  h_4(state, unused, out_7891836014386280533);
}
void pose_H_4(double *state, double *unused, double *out_4168392537667429128) {
  H_4(state, unused, out_4168392537667429128);
}
void pose_h_10(double *state, double *unused, double *out_2167011199429546167) {
  h_10(state, unused, out_2167011199429546167);
}
void pose_H_10(double *state, double *unused, double *out_1658118238152752437) {
  H_10(state, unused, out_1658118238152752437);
}
void pose_h_13(double *state, double *unused, double *out_5830852475791796750) {
  h_13(state, unused, out_5830852475791796750);
}
void pose_H_13(double *state, double *unused, double *out_956118712335096327) {
  H_13(state, unused, out_956118712335096327);
}
void pose_h_14(double *state, double *unused, double *out_2901505810545585265) {
  h_14(state, unused, out_2901505810545585265);
}
void pose_H_14(double *state, double *unused, double *out_205151681327944599) {
  H_14(state, unused, out_205151681327944599);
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
