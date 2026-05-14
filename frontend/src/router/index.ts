import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import MeetingDetail from '../views/MeetingDetail.vue'
import Broadcast from '../views/Broadcast.vue'
import Settings from '../views/Settings.vue'
export default createRouter({history:createWebHistory(),routes:[{path:'/',component:Home},{path:'/meeting/:id',component:MeetingDetail},{path:'/broadcast/:id',component:Broadcast},{path:'/settings',component:Settings}]})
